from typing import TypedDict, Annotated
from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import add_messages


system_prompt = (
    "You're a smart assistant that carefully helps to solve complex tasks.\n"
    " Given a general plan to solve a task and a specific step, work on this step. "
    " Don't assume anything, keep in minds things might change and always try to "
    "use tools to double-check yourself. "  # Fixed: removed invalid \m escape
    " Use a calculator for mathematical computations, use Search to gather "
    "for information about common facts, fresh events and news, use Arxiv to get "
    "ideas on recent research and use Wikipedia for common knowledge."
)

step_template = (
    "Given the task and the plan, try to execute on a specific step of the plan.\n"
    "TASK:\n{task}\n\nPLAN:\n{plan}\n\nSTEP TO EXECUTE:\n{step}\n"
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("user", step_template),
])


# Fixed: Use TypedDict instead of inheriting from AgentState
# This avoids the "managed channels" error
class StepState(TypedDict):
    """State schema for the execution agent with custom fields."""
    messages: Annotated[list, add_messages]  # Required for agent functionality
    plan: str
    step: str
    task: str


# Note: You'll need to define llm, tools, and calculator_tool before this line
# execution_agent = create_agent(
#     model=llm,
#     tools=tools+[calculator_tool],
#     state_schema=StepState,
#     system_prompt=prompt_template
# )
