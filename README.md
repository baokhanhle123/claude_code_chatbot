# Claude Code Chatbot with LangChain Tools

This repository demonstrates how to set up and use LangChain tools with Google's Gemini model, including the correct way to import `load_tools` in modern LangChain versions.

## The Problem (ImportError Fix)

If you're getting this error:
```python
ImportError: cannot import name 'load_tools' from 'langchain.agents'
```

**The Solution:**

❌ **Old way (doesn't work):**
```python
from langchain.agents import load_tools
```

✅ **New way (correct):**
```python
from langchain_community.agent_toolkits.load_tools import load_tools
```

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your environment variables:
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

3. Get your Google API key from: https://makersuite.google.com/app/apikey

## Usage

### Option 1: Python Script
```bash
python example_agent_setup.py
```

### Option 2: Jupyter Notebook
```bash
jupyter notebook example_notebook.ipynb
```

## What's Included

- **requirements.txt**: All necessary dependencies
- **example_agent_setup.py**: Python script showing correct imports and usage
- **example_notebook.ipynb**: Interactive Jupyter notebook with step-by-step examples
- **.env.example**: Template for environment variables

## Available Tools

The examples demonstrate loading these tools:
- **ddg-search**: DuckDuckGo search for current information
- **arxiv**: Search academic papers on arXiv
- **wikipedia**: Search Wikipedia for general knowledge

## Why the Change?

LangChain has been restructured into multiple packages for better modularity. The `load_tools` function is now part of `langchain-community` package, which contains community-contributed integrations and tools.

## Requirements

- Python 3.9+
- LangChain 0.1.0+
- Google API key for Gemini access
