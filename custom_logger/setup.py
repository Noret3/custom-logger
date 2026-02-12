"""One-call logging configuration for applications.

``configure_logging`` wires up console output, user-supplied handlers,
and per-logger level overrides in a single function call.
"""

import logging
import sys

from .filters import AsyncModeFilter
from .formatter import get_console_formatter


def configure_logging(
    *,
    logger_name: str = "app",
    log_level: str | int = "INFO",
    extra_logger_names: list[str] | None = None,
    handlers: list[logging.Handler] | None = None,
    logger_overrides: dict[str, int] | None = None,
) -> logging.Logger:
    """Set up the root logger with console and optional extra handlers.

    Args:
        logger_name: Name of the primary application logger.
        log_level: Level for the primary (and extra) loggers.
        extra_logger_names: Additional logger names to set to *log_level*.
        handlers: Additional handlers to attach to the root logger.
        logger_overrides: Mapping of logger name to level for fine-grained
            control.

    Returns:
        The configured primary ``logging.Logger`` instance.
    """
    root = logging.getLogger()
    root.setLevel(logging.WARNING)

    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(get_console_formatter())
    console.addFilter(AsyncModeFilter())
    root.addHandler(console)

    for handler in handlers or []:
        root.addHandler(handler)

    logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)

    for name in extra_logger_names or []:
        logging.getLogger(name).setLevel(log_level)

    if logger_overrides:
        for name, level in logger_overrides.items():
            logging.getLogger(name).setLevel(level)

    return logger
