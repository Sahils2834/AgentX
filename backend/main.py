
from backend.agent import run_agent


def main():

    print("\n========================================")
    print("             AGENTX")
    print("========================================")
    print("AI Agent with LangChain and Gemini")
    print("Tools: Calculator | Web Search | Code Executor")
    print("========================================")

    while True:

        query = input("\nEnter your request: ").strip()

        if query.lower() in ["exit", "quit"]:
            print("Shutting down AgentX.")
            break

        if not query:
            print("Please enter a valid request.")
            continue

        response = run_agent(query)

        print("\nAgentX Response:")
        print(response)


if __name__ == "__main__":
    main()
