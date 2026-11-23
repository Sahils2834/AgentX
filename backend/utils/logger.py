
import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "agent.log"

logger = logging.getLogger("AgentX")
logger.setLevel(logging.INFO)

if not logger.handlers:
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def log_agent_start(query: str):
    logger.info("=" * 70)
    logger.info("NEW AGENT REQUEST")
    logger.info("User Query: %s", query)


def log_tool_call(tool_name: str, arguments):
    logger.info("[TOOL SELECTED] %s", tool_name)
    logger.info("[TOOL INPUT] %s", arguments)


def log_tool_result(tool_name: str, result):
    logger.info("[TOOL RESULT] %s", tool_name)
    logger.info("%s", str(result)[:5000])


def log_agent_final(response):
    logger.info("[FINAL RESPONSE]")
    logger.info("%s", str(response)[:5000])
    logger.info("=" * 70)


def log_agent_error(error):
    logger.exception("[AGENT ERROR] %s", error)
