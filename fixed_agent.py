from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_google_vertexai import ChatVertexAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableLambda, RunnableConfig
from langchain_core.tools import convert_runnable_to_tool
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain.agents import create_agent
from typing import TypedDict, Annotated, Literal
import operator
from langgraph.graph import add_messages, StateGraph, START, END
from langchain_core.messages import HumanMessage
import numexpr as ne

# ============= PLANNER SETUP =============
class Plan(BaseModel):
    """Plan to follow in future"""
    steps: list[str] = Field(
        description="different steps to follow, should be in sorted order"
    )

system_prompt_template = (
    "For the given task, come up with a step by step plan.\n"
    "This plan should involve individual tasks, that if executed correctly will "
    "yield the correct answer. Do not add any superfluous steps.\n"
    "The result of the final step should be the final answer. Make sure that each "
    "step has all the information needed - do not skip steps."
)

planner_prompt = ChatPromptTemplate.from_messages(
    [("system", system_prompt_template),
     ("user", "Prepare a plan how to solve the following task:\n{task}\n")]
)

planner = planner_prompt | ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=1.0
).with_structured_output(Plan)

# ============= CALCULATOR TOOL SETUP =============
class CalculatorArgs(BaseModel):
    expression: str = Field(description="Mathematical expression to be evaluated")

def calculator(state: CalculatorArgs, config: RunnableConfig) -> str:
    expression = state.expression  # Access as attribute, not dict
    math_constants = config.get("configurable", {}).get("math_constants", {})
    result = ne.evaluate(expression.strip(), local_dict=math_constants)
    return str(result)

calculator_with_retry = RunnableLambda(calculator).with_retry(
    wait_exponential_jitter=True,
    stop_after_attempt=3,
)

calculator_tool = convert_runnable_to_tool(
    calculator_with_retry,
    name="calculator",
    description=(
        "Calculates a single mathematical expression, incl. complex numbers."
        "\nAlways add * to operations, examples:\n7*3i -> 73i\n"
        "7*pi**2 -> 7pi**2"
    ),
    args_schema=CalculatorArgs,
    arg_types={"expression": "str"},
)

# ============= LOAD EXTERNAL TOOLS =============
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")

tools = load_tools(
    tool_names=["ddg-search", "arxiv", "wikipedia"],
    llm=llm
)

# ============= EXECUTION AGENT SETUP =============
system_prompt = (
    "You're a smart assistant that carefully helps to solve complex tasks.\n"
    "Given a general plan to solve a task and a specific step, work on this step. "
    "Don't assume anything, keep in minds things might change and always try to "
    "use tools to double-check yourself. "
    "Use a calculator for mathematical computations, use Search to gather "
    "information about common facts, fresh events and news, use Arxiv to get "
    "ideas on recent research and use Wikipedia for common knowledge."
)

class StepState(TypedDict):
    messages: Annotated[list, add_messages]
    plan: str
    step: str
    task: str

# FIX: Pass only the string system_prompt, not the template
execution_agent = create_agent(
    model=llm,
    tools=tools + [calculator_tool],
    state_schema=StepState,
    system_prompt=system_prompt  # Pass string, not ChatPromptTemplate
)

# ============= PLAN EXECUTION GRAPH SETUP =============
class PlanState(TypedDict):
    task: str
    plan: Plan
    past_steps: Annotated[list[str], operator.add]
    final_response: str

def get_current_step(state: PlanState) -> int:
    """Returns the number of current step to be executed."""
    return len(state.get("past_steps", []))

def get_full_plan(state: PlanState) -> str:
    """Returns formatted plan with step numbers and past results."""
    full_plan = []
    for i, step in enumerate(state["plan"].steps):
        full_step = f"# {i+1}. Planned step: {step}\n"
        if i < get_current_step(state):
            full_step += f"Result: {state['past_steps'][i]}\n"
        full_plan.append(full_step)
    return "\n".join(full_plan)

final_prompt = PromptTemplate.from_template(
    "You're a helpful assistant that has executed on a plan. "
    "Given the results of the execution, prepare the final response.\n"
    "Don't assume anything\nTASK:\n{task}\n\nPLAN WITH RESULTS:\n{plan}\n"
    "FINAL RESPONSE:\n"
)

async def _build_initial_plan(state: PlanState) -> PlanState:
    plan = await planner.ainvoke(state["task"])
    return {"plan": plan}

async def _run_step(state: PlanState) -> PlanState:
    plan = state["plan"]
    current_step = get_current_step(state)

    # FIX: Format the user message properly and pass it via messages
    user_message_content = (
        f"Given the task and the plan, try to execute on a specific step of the plan.\n"
        f"TASK:\n{state['task']}\n\n"
        f"PLAN:\n{get_full_plan(state)}\n\n"
        f"STEP TO EXECUTE:\n{plan.steps[current_step]}\n"
    )

    step = await execution_agent.ainvoke({
        "messages": [HumanMessage(content=user_message_content)],
        "plan": get_full_plan(state),
        "step": plan.steps[current_step],
        "task": state["task"]
    })
    return {"past_steps": [step["messages"][-1].content]}

async def _get_final_response(state: PlanState) -> PlanState:
    final_response = await (final_prompt | llm).ainvoke({
        "task": state["task"],
        "plan": get_full_plan(state)
    })
    return {"final_response": final_response.content}

def _should_continue(state: PlanState) -> Literal["run", "response"]:
    if get_current_step(state) < len(state["plan"].steps):
        return "run"
    return "response"

# ============= BUILD THE GRAPH =============
builder = StateGraph(PlanState)
builder.add_node("initial_plan", _build_initial_plan)
builder.add_node("run", _run_step)
builder.add_node("response", _get_final_response)

builder.add_edge(START, "initial_plan")
builder.add_edge("initial_plan", "run")
builder.add_conditional_edges("run", _should_continue)
builder.add_edge("response", END)

graph = builder.compile()

# ============= VISUALIZATION (optional) =============
# Uncomment these lines if you're running in Jupyter and want to see the graph
# from IPython.display import Image, display
# display(Image(graph.get_graph().draw_mermaid_png()))

# ============= EXECUTION EXAMPLE =============
async def main():
    task = "Write a strategic one-pager of building an AI startup?"
    result = await graph.ainvoke({"task": task})
    print("Final Response:")
    print(result["final_response"])
    return result

# To run: asyncio.run(main())
