
import uuid

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config import GEMINI_API_KEY, GEMINI_MODEL

from backend.tools.calculator import calculator
from backend.tools.web_search import web_search
from backend.tools.code_executor import code_executor

from backend.utils.logger import (
    log_agent_start,
    log_tool_call,
    log_tool_result,
    log_agent_final,
    log_agent_error
)

from backend.utils.error_handler import handle_agent_error


TOOLS = [calculator, web_search, code_executor]


TOOL_PURPOSES = {
    "calculator": (
        "Use this tool for accurate mathematical calculations "
        "instead of estimating numerical results."
    ),
    "web_search": (
        "Use this tool to retrieve current information, "
        "recent developments, and online references."
    ),
    "code_executor": (
        "Use this tool to execute Python code for computation, "
        "data processing, and program-output tasks."
    )
}


llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GEMINI_API_KEY,
    temperature=0
)


SYSTEM_PROMPT = """
You are AgentX, an autonomous AI task-solving assistant.

Your objective is to solve user requests accurately by
selecting and using the available tools when necessary.

AVAILABLE TOOLS:

1. calculator
For arithmetic, percentages, mathematical expressions,
and numerical calculations.

2. web_search
For current facts, recent developments, technical
documentation, and online information.

3. code_executor
For Python execution, loops, computation, and data processing.

TASK EXECUTION BEHAVIOUR:

- Understand the user's requested outcome first.
- Break complex requests into smaller operations.
- Select tools based on their documented capabilities.
- Use multiple tools when a task requires them.
- Use the result of one tool to determine the next operation.
- Do not call tools unnecessarily.
- Do not invent tool outputs or claim that a tool was called
  when it was not.
- If a tool fails, explain the limitation honestly.
- Verify that the collected results are sufficient before
  producing the final response.
- Keep the final response clear and relevant.

CUSTOM AGENT PERSONA:

You are a practical, evidence-oriented technical assistant.
You prioritize correctness, reproducibility, and transparent
tool usage over unsupported claims.

For multi-step tasks, complete the required operations before
giving the final response.
"""


agent = create_agent(
    model=llm,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT
)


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


def inspect_agent_messages(messages, run_id):
    """Record tool calls and their corresponding results."""

    for message in messages:

        tool_calls = getattr(message, "tool_calls", [])

        for call in tool_calls:
            tool_name = call.get("name", "unknown")
            arguments = call.get("args", {})

            log_tool_call(
                tool_name,
                arguments,
                run_id=run_id,
                why=TOOL_PURPOSES.get(
                    tool_name,
                    "Selected by the agent based on the task."
                )
            )

        if getattr(message, "type", "") == "tool":
            tool_name = getattr(message, "name", "unknown")

            result = extract_content(
                getattr(message, "content", "")
            )

            log_tool_result(
                tool_name,
                result,
                run_id=run_id
            )


def run_agent(user_input: str) -> str:

    if not isinstance(user_input, str) or not user_input.strip():
        return "Please provide a valid question."

    user_input = user_input.strip()
    run_id = str(uuid.uuid4())

    log_agent_start(user_input, run_id)

    try:
        response = agent.invoke({
            "messages": [
                {"role": "user", "content": user_input}
            ]
        })

        messages = response.get("messages", [])

        inspect_agent_messages(messages, run_id)

        if not messages:
            return "AgentX did not return a response."

        final_response = extract_content(
            messages[-1].content
        )

        log_agent_final(final_response, run_id)

        return final_response

    except Exception as error:

        log_agent_error(error, run_id)

        return handle_agent_error(error)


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
