
import json
import logging
import uuid

from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = PROJECT_ROOT / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

TRACE_FILE = LOG_DIR / "agent_trace.jsonl"
LOG_FILE = LOG_DIR / "agent.log"

logger = logging.getLogger("AgentX")
logger.setLevel(logging.INFO)

if not logger.handlers:
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_FILE, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def log_trace(event, run_id=None, **details):
    """Write a structured execution event to JSONL."""

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id or str(uuid.uuid4()),
        "event": event,
        **details
    }

    with open(TRACE_FILE, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(record, ensure_ascii=False, default=str) + "\n"
        )


def log_agent_start(user_input, run_id=None):
    logger.info("Agent started: %s", user_input)
    log_trace(
        "agent_start",
        run_id,
        input=user_input
    )


def log_tool_call(tool_name, arguments, run_id=None, why=None):
    logger.info("Tool called: %s | Input: %s", tool_name, arguments)

    log_trace(
        "tool_call",
        run_id,
        tool=tool_name,
        input=arguments,
        why=why or "Selected according to the tool's documented purpose."
    )


def log_tool_result(tool_name, result, run_id=None):
    logger.info("Tool result: %s | %s", tool_name, result)

    log_trace(
        "tool_result",
        run_id,
        tool=tool_name,
        result=str(result)
    )


def log_agent_final(final_response, run_id=None):
    logger.info("Agent completed successfully.")
    log_trace(
        "agent_final",
        run_id,
        output=final_response
    )


def log_agent_error(error, run_id=None):
    logger.exception("Agent execution failed: %s", error)
    log_trace(
        "agent_error",
        run_id,
        error=str(error),
        error_type=type(error).__name__
    )
