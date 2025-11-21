"""
Example: Setting up LangChain tools with Google Gemini

This script demonstrates the correct way to import and use load_tools
with LangChain and Google's Gemini model.
"""

# CORRECT IMPORT - load_tools is now in langchain_community
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain import hub
import os

# Initialize the LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    temperature=0.7,
    # Make sure to set GOOGLE_API_KEY in your environment or .env file
)

# Load the tools - CORRECTED VERSION
tools = load_tools(
    tool_names=["ddg-search", "arxiv", "wikipedia"],
    llm=llm
)

# Optional: Create an agent to use these tools
def create_agent_with_tools():
    """Create a ReAct agent with the loaded tools"""
    # Get the ReAct prompt from LangChain hub
    prompt = hub.pull("hwchase17/react")

    # Create the agent
    agent = create_react_agent(llm, tools, prompt)

    # Create an agent executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )

    return agent_executor

# Example usage
if __name__ == "__main__":
    # Check if API key is set
    if not os.getenv("GOOGLE_API_KEY"):
        print("Warning: GOOGLE_API_KEY not found in environment variables")
        print("Please set it before running: export GOOGLE_API_KEY='your-api-key'")
    else:
        print("✓ Tools loaded successfully!")
        print(f"✓ Available tools: {[tool.name for tool in tools]}")

        # Example: Create and use the agent
        agent_executor = create_agent_with_tools()

        # Test query
        # result = agent_executor.invoke({
        #     "input": "What are the latest developments in quantum computing?"
        # })
        # print(result)
