
# AgentX — LangChain AI Agent

An autonomous AI agent built using LangChain, LangGraph and Google Gemini.
AgentX can select and execute external tools to solve user requests rather
than relying exclusively on generated text.

## Features

- Autonomous tool selection
- Real-time web search
- Mathematical calculations
- Restricted Python code execution
- Multi-step tool orchestration
- Tool input and output logging
- Graceful error handling
- Gemini-powered responses

## Technology Stack

- Python
- LangChain
- LangGraph
- Google Gemini
- DDGS
- Pytest

## Available Tools

| Tool | Function |
|---|---|
| Calculator | Accurate mathematical operations |
| Web Search | Retrieves current online information |
| Code Executor | Executes restricted Python code |

## Project Structure

```text
AgentX/
├── backend/
│   ├── agent.py
│   ├── main.py
│   ├── config.py
│   ├── tools/
│   └── utils/
├── tests/
├── logs/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AgentX
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.8-flash
```

## Run the Agent

```bash
cd backend
python main.py
```

## Example Evaluation Scenarios

### 1. Direct Answer

Input:

What is the difference between Python and Java?

Expected behaviour:

AgentX answers directly without unnecessary tool calls.

### 2. Calculator Tool

Input:

Calculate 987654 multiplied by 876543.

Expected behaviour:

AgentX selects the calculator and returns its result.

### 3. Multi-Step Tool Use

Input:

Search for India's population, then calculate 2% of the population using
the calculator. Include the source and calculation.

Expected behaviour:

1. AgentX calls web_search.
2. It examines the search results.
3. It extracts a population figure from a source.
4. It calls calculator using that figure.
5. It generates a final response with the source and calculation.

Actual logs and verified outputs will be added after integration testing.

## Error Handling

AgentX handles invalid inputs, search failures, calculation errors,
code execution failures and unexpected agent exceptions.

## Logging

Tool calls, arguments, results, timestamps and final responses are recorded
in `logs/agent.log`.

## Security

- API keys are stored in environment variables.
- `.env` is excluded from Git.
- Python code execution uses a restricted execution mechanism.
- The code execution tool is intended for controlled inputs and is not
  a hardened public multi-user sandbox.

## Author

Sahil Shete
