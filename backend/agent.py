
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from config import GEMINI_API_KEY, GEMINI_MODEL

from tools.calculator import calculator
from tools.web_search import web_search
from tools.code_executor import code_executor

from utils.logger import (
    log_agent_start,
    log_tool_call,
    log_tool_result,
    log_agent_final,
    log_agent_error
)

from utils.error_handler import handle_agent_error


# --------------------------------------------------
# 1. REGISTER TOOLS
# --------------------------------------------------

TOOLS = [
    calculator,
    web_search,
    code_executor
]


# --------------------------------------------------
# 2. INITIALIZE GEMINI
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GEMINI_API_KEY,
    temperature=0
)


# --------------------------------------------------
# 3. AGENT SYSTEM PROMPT
# --------------------------------------------------

SYSTEM_PROMPT = """
You are AgentX, an autonomous AI agent that solves
user requests using tools when necessary.

AVAILABLE TOOLS:

1. calculator
Use this tool for accurate arithmetic, percentages,
large numbers, mathematical expressions and calculations.

2. web_search
Use this tool to retrieve real-time information,
recent developments, current facts, technical
documentation and online resources.

3. code_executor
Use this tool when actual Python code execution,
program output, loops, data processing or computation
is required.

BEHAVIOUR:

- Understand the user's request before responding.
- Answer simple general knowledge questions directly.
- Do not call tools unnecessarily.
- Use calculator instead of estimating mathematical results.
- Use web_search for information that may have changed.
- Use code_executor when actual code execution is needed.
- You may call multiple tools in sequence.
- Use the result of one tool to decide the next step.
- Examine tool results before producing the final response.
- Never invent tool results.
- If a tool returns an error, explain the problem
  and attempt another reasonable approach if possible.
- Clearly explain the result to the user.

For multi-step tasks, complete all required tool
operations before providing the final response.

Do not claim that a tool was used unless it was
actually called.
"""


# --------------------------------------------------
# 4. CREATE LANGCHAIN AGENT
# --------------------------------------------------

agent = create_agent(
    model=llm,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT
)


# --------------------------------------------------
# 5. HELPER: EXTRACT MESSAGE CONTENT
# --------------------------------------------------

def extract_content(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for item in content:
            if isinstance(item, dict):
                text = item.get("text")
                if text:
                    parts.append(text)
            else:
                parts.append(str(item))

        return "\n".join(parts)

    return str(content)


# --------------------------------------------------
# 6. PROCESS AGENT MESSAGE HISTORY
# --------------------------------------------------

def inspect_agent_messages(messages):

    for message in messages:

        # Model-generated tool requests
        tool_calls = getattr(message, "tool_calls", [])

        for call in tool_calls:
            tool_name = call.get("name", "unknown")
            arguments = call.get("args", {})

            log_tool_call(tool_name, arguments)

        # Actual tool execution results
        if getattr(message, "type", "") == "tool":

            tool_name = getattr(message, "name", "unknown")
            result = extract_content(
                getattr(message, "content", "")
            )

            log_tool_result(tool_name, result)


# --------------------------------------------------
# 7. MAIN AGENT FUNCTION
# --------------------------------------------------

def run_agent(user_input: str) -> str:

    if not isinstance(user_input, str) or not user_input.strip():
        return "Please provide a valid question."

    user_input = user_input.strip()

    log_agent_start(user_input)

    try:

        response = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        })

        messages = response.get("messages", [])

        # Log actual tool requests and their results
        inspect_agent_messages(messages)

        if not messages:
            return "AgentX did not return a response."

        final_response = extract_content(messages[-1].content)

        log_agent_final(final_response)

        return final_response

    except Exception as error:

        log_agent_error(error)

        return handle_agent_error(error)


# --------------------------------------------------
# 8. COMMAND LINE INTERFACE
# --------------------------------------------------

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("                 AGENTX AI")
    print("=" * 55)

    print("Model:", GEMINI_MODEL)
    print("Available Tools: Calculator | Web Search | Code Executor")
    print("Type 'exit' to stop.")
    print("=" * 55)

    while True:

        try:
            query = input("\nYou: ").strip()

            if query.lower() in ["exit", "quit", "bye"]:
                print("\nAgentX: Goodbye!")
                break

            if not query:
                continue

            print("\nAgentX is processing your request...\n")

            result = run_agent(query)

            print("\nAgentX:", result)

        except KeyboardInterrupt:
            print("\n\nAgentX: Session interrupted. Goodbye!")
            break
