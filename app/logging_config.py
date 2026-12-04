import logging
import re
from pathlib import Path
from traceback import extract_tb

import structlog

SENSITIVE_KEYS = {"password", "token", "api_key", "authorization", "secret"}
SAFE_IDENTIFIER = re.compile(r"[A-Za-z0-9_-]{1,64}")


def safe_device_id(device_id: str) -> str:
    return device_id if SAFE_IDENTIFIER.fullmatch(device_id) else "[invalid id]"


def redact_fields(_logger, _method, event):
    for key in event.keys() & {key for key in event if key.lower() in SENSITIVE_KEYS}:
        event[key] = "***"
    return event


def safe_stack(_logger, _method, event):
    exc_info = event.pop("exc_info", None)
    if isinstance(exc_info, BaseException):
        event["stack"] = [
            {"file": Path(frame.filename).name, "line": frame.lineno, "function": frame.name}
            for frame in extract_tb(exc_info.__traceback__)
        ]
    return event


def configure_logging() -> None:
    logger = logging.getLogger("netpulse")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            safe_stack,
            redact_fields,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
    )
