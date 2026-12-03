
def handle_agent_error(error: Exception) -> str:
    error_name = type(error).__name__
    error_text = str(error).lower()

    # Gemini quota exhaustion
    if (
        "resource_exhausted" in error_text
        or "quota exceeded" in error_text
        or "429" in error_text
    ):
        return (
            "AgentX Error (QUOTA_EXCEEDED): "
            "The Gemini API quota has been exhausted. "
            "Please check your API quota or try again later."
        )

    # Gemini service unavailable
    if (
        "service unavailable" in error_text
        or "503" in error_text
        or "high demand" in error_text
    ):
        return (
            "AgentX Error (SERVICE_UNAVAILABLE): "
            "The Gemini service is temporarily unavailable. "
            "Please try again later."
        )

    error_messages = {
        "TimeoutError": (
            "The request timed out. Please try again."
        ),
        "ConnectionError": (
            "Unable to connect to the AI service. "
            "Check your internet connection."
        ),
        "ValueError": (
            "A configuration or input error occurred."
        ),
        "PermissionError": (
            "The agent does not have permission "
            "to perform this operation."
        )
    }

    message = error_messages.get(
        error_name,
        "An unexpected error occurred while processing your request."
    )

    return f"AgentX Error ({error_name}): {message}"
