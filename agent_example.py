"""Example usage of the calculator tool with a LangChain agent."""

from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from calculator_tool import calculator_tool

# Initialize the LLM (you'll need to set ANTHROPIC_API_KEY environment variable)
llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")

# Create the agent with the calculator tool
agent = create_react_agent(llm, [calculator_tool])

# Example configuration (optional)
config = {"configurable": {"thread_id": "1"}}

# Test the agent with the complex number question
print("Question: How much is (2+3i)^2?")
print("\nAgent Response:")
print("=" * 80)

for event in agent.stream(
    {"messages": [("user", "How much is (2+3i)^2")]},
    stream_mode="values",
    config=config
):
    event["messages"][-1].pretty_print()

print("\n" + "=" * 80)

# Additional test cases
test_cases = [
    "What is 2 ** 8?",
    "Calculate (1+i) * (1-i)",
    "What's the square root behavior? Try (4+3i)^2",
]

print("\nAdditional test cases:")
for test in test_cases:
    print(f"\nQuestion: {test}")
    print("-" * 80)
    for event in agent.stream(
        {"messages": [("user", test)]},
        stream_mode="values",
        config=config
    ):
        event["messages"][-1].pretty_print()
