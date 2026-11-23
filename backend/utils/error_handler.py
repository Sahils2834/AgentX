
def handle_agent_error(error: Exception) -> str:
    error_name = type(error).__name__

    error_messages = {
        "TimeoutError": "The request timed out. Please try again.",
        "ConnectionError": "Unable to connect to the AI service. Check your internet connection.",
        "ValueError": "A configuration or input error occurred.",
        "PermissionError": "The agent does not have permission to perform this operation."
    }

    message = error_messages.get(
        error_name,
        "An unexpected error occurred while processing your request."
    )

    return f"AgentX Error ({error_name}): {message}"
