# AgentX — Autonomous AI Agent

AgentX is a tool-using AI agent built with Python, LangChain, LangGraph, and Google Gemini. It can interpret user requests, select appropriate tools, execute tasks, and generate responses based on tool outputs.

The project demonstrates autonomous agent architecture, tool integration, multi-step task orchestration, customized agent behavior, structured logging, error handling, and evaluation.

## Features

- Gemini-powered AI agent
- Customized system prompt and assistant persona
- Autonomous tool selection through LangChain
- Mathematical calculations
- Live web search using DuckDuckGo
- Restricted Python code execution
- Multi-step tool orchestration capability
- Tool-call and tool-result tracing
- Structured JSONL execution logs
- Error handling for API quota and service availability issues
- Automated tool-level and agent-level evaluation

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Agent Framework | LangChain |
| Orchestration | LangGraph |
| LLM | Google Gemini |
| Web Search | DDGS |
| Testing | Pytest |
| Configuration | Python dotenv |
| Logging | Python logging and JSONL |

## Available Tools

| Tool | Description |
|---|---|
| Calculator | Evaluates mathematical expressions using a restricted AST evaluator |
| Web Search | Retrieves online search results using DuckDuckGo |
| Code Executor | Executes a restricted subset of Python in a separate process |

## Project Structure

```text
AgentX/
├── backend/
│   ├── agent.py
│   ├── main.py
│   ├── config.py
│   ├── tools/
│   │   ├── calculator.py
│   │   ├── web_search.py
│   │   └── code_executor.py
│   └── utils/
│       ├── logger.py
│       └── error_handler.py
├── evaluation/
│   ├── test_cases.json
│   ├── agent_test_cases.json
│   ├── run_evaluation.py
│   ├── run_agent_evaluation.py
│   ├── FAILURE_ANALYSIS.md
│   └── reports/
├── tests/
├── logs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AgentX
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate it

Windows:

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.8-flash
```

Never commit your actual API key.

## Running AgentX

From the project root:

```bash
python -m backend.main
```

## Running Tests

Run the automated unit and tool tests:

```bash
python -m pytest tests -v
```

## Evaluation Framework

AgentX includes two evaluation levels.

### 1. Tool-Level Evaluation

Run:

```bash
python -m evaluation.run_evaluation
```

This evaluates individual tools, deterministic integration workflows, and logging behavior.

**Recorded results:**

| Metric | Result |
|---|---:|
| Total tests | 11 |
| Passed | 11 |
| Failed | 0 |
| Blocked | 0 |
| Pass rate | 100% |

### 2. Agent-Level Evaluation

Run:

```bash
python -m evaluation.run_agent_evaluation
```

This evaluates agent behavior, expected tool selection, calculations, multi-step task scenarios, and provider error handling.

**Recorded results:**

| Metric | Result |
|---|---:|
| Total tests | 10 |
| Passed | 1 |
| Failed | 0 |
| Blocked | 9 |
| Executed | 1 |
| Executed-test pass rate | 100% |
| Execution coverage | 10% |

The live agent evaluation encountered a Gemini API `429 RESOURCE_EXHAUSTED` quota response. A provider circuit breaker prevented unnecessary subsequent API requests, and the remaining live tests were marked as blocked rather than failed.

The one executed test verified local provider-error handling. Therefore, the agent-level results do not establish a 100% autonomous-agent success rate. Live autonomous tool selection and multi-step execution remain pending a successful provider evaluation run.

Generated JSON and HTML evaluation reports are available in `evaluation/reports/`.

## Logging and Execution Tracing

AgentX records execution information in:

- `logs/agent.log` — application and diagnostic logs.
- `logs/agent_trace.jsonl` — structured execution events.

Trace events include:

- Agent execution start
- Tool name and input
- Documented purpose of the selected tool
- Tool output
- Final response
- Error information

The current implementation inspects the agent messages after invocation completes. The recorded tool purpose describes the tool's documented role; it is not a record of the model's private reasoning.

## Error Handling

AgentX handles:

- Invalid user inputs
- Calculation errors
- Code validation and execution errors
- Web search failures
- Gemini API quota exhaustion
- Temporary provider unavailability
- Unexpected agent exceptions

A provider circuit breaker is also included in the agent-level evaluation runner to avoid repeatedly calling an unavailable or quota-limited provider.

## Security and Limitations

- API keys are loaded from environment variables.
- `.env` is excluded from version control.
- The calculator uses an AST-based allowlist.
- The Python executor validates supported syntax and executes code in a separate process with a timeout and restricted built-ins.
- The code executor is not a hardened security sandbox and should not be exposed to untrusted users as a production isolation boundary.
- Web search results depend on external search availability.
- Gemini API quota and service availability can affect live agent execution.
- Autonomous multi-step behavior requires further live provider evaluation.

## Author

**Sahil Shete**

