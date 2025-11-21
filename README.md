# Claude Code Chatbot Repository

This repository is set up for use with Claude Code website as a chatbot interface.

## Purpose

This is a minimal repository that allows you to use Claude Code website in chatbot mode - for asking questions and getting answers without making changes to the repository.

## Calculator Tool Fix for LangChain

This repository now contains a fixed calculator tool that properly handles complex number expressions.

### Problem

The original calculator tool failed when evaluating complex number expressions like `(2+3i)^2` due to:

1. **Syntax incompatibility**: Python uses `j` for imaginary numbers, not `i`
2. **Wrong power operator**: The expression used `^` (XOR in Python) instead of `**` (exponentiation)
3. **numexpr limitations**: The `numexpr` library doesn't properly support complex numbers

### Solution

The fixed calculator tool (`calculator_tool.py`) addresses these issues by:

1. **Converting notation**: Automatically replaces `i` with `j` for complex numbers
2. **Fixing operators**: Converts `^` to `**` for proper exponentiation
3. **Using Python eval**: Uses Python's built-in `eval()` instead of `numexpr` to properly handle complex numbers
4. **Safe evaluation**: Restricts the evaluation namespace for security

### Usage

#### Basic Usage

```python
from calculator_tool import calculator

# Complex numbers
result = calculator("(2+3i)^2")  # Returns: '(-5+12j)'

# Regular expressions
result = calculator("2**3")  # Returns: '8'
```

#### With LangChain Agent

```python
from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from calculator_tool import calculator_tool

llm = ChatAnthropic(model="claude-3-5-sonnet-20241022")
agent = create_react_agent(llm, [calculator_tool])

for event in agent.stream(
    {"messages": [("user", "How much is (2+3i)^2")]},
    stream_mode="values"
):
    event["messages"][-1].pretty_print()
```

### Installation

```bash
pip install -r requirements.txt
```

Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Running Examples

```bash
# Test the calculator directly
python calculator_tool.py

# Run the agent example
python agent_example.py
```

### Expected Output

For `(2+3i)^2`:
- **Input**: `(2+3i)^2`
- **Normalized**: `(2+3j)**2`
- **Result**: `(-5+12j)`

This is correct because: (2+3i)² = 4 + 12i + 9i² = 4 + 12i - 9 = -5 + 12i

## Usage with Claude Code Website

When using Claude Code website with this repository:
- Use it for asking questions, getting explanations, and learning
- The repository itself doesn't contain project code - it's just a workspace for chatbot interactions

## Note

To ensure Claude Code acts only as a chatbot:
- Simply ask questions and request explanations
- Avoid asking Claude Code to create branches, make commits, or open pull requests
- The behavior depends on your instructions to Claude Code
