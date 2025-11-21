from typing import TypedDict, Annotated
from langchain.agents import create_agent
from langgraph.graph import add_messages


# Combined system prompt that includes context about task, plan, and step
# The create_agent function expects a string, not a ChatPromptTemplate
system_prompt = (
    "You're a smart assistant that carefully helps to solve complex tasks.\n"
    "Given a general plan to solve a task and a specific step, work on this step. "
    "Don't assume anything, keep in minds things might change and always try to "
    "use tools to double-check yourself. "
    "Use a calculator for mathematical computations, use Search to gather "
    "information about common facts, fresh events and news, use Arxiv to get "
    "ideas on recent research and use Wikipedia for common knowledge.\n\n"
    "You will receive the following information in the state:\n"
    "- task: The overall task to accomplish\n"
    "- plan: The complete plan with multiple steps\n"
    "- step: The specific step you need to execute now\n\n"
    "Focus on executing the current step while keeping the overall task and plan in mind."
)


# Fixed: Use TypedDict instead of inheriting from AgentState
# This avoids the "managed channels" error
class StepState(TypedDict):
    """State schema for the execution agent with custom fields."""
    messages: Annotated[list, add_messages]  # Required for agent functionality
    plan: str
    step: str
    task: str


# Note: You'll need to define llm, tools, and calculator_tool before this line
# Example usage:
# execution_agent = create_agent(
#     model=llm,
#     tools=tools+[calculator_tool],
#     state_schema=StepState,
#     system_prompt=system_prompt  # Pass the string, not a ChatPromptTemplate
# )
