
from unittest.mock import patch

from backend.agent import run_agent


def test_empty_input():
    assert run_agent("") == "Please provide a valid question."


@patch("backend.agent.agent.invoke")
def test_agent_returns_final_response(mock_invoke):

    class FakeMessage:
        type = "ai"
        content = "Python is a programming language."
        tool_calls = []

    mock_invoke.return_value = {
        "messages": [FakeMessage()]
    }

    result = run_agent("What is Python?")

    assert result == "Python is a programming language."


@patch("backend.agent.agent.invoke")
def test_agent_handles_failure(mock_invoke):

    mock_invoke.side_effect = ConnectionError("Service unavailable")

    result = run_agent("Explain Python")

    assert "error" in result.lower()
