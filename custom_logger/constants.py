"""General-purpose constants for the custom_logger package.

Centralises console formatting defaults and thread pool settings used
across the logging library.
"""

CONSOLE_FORMAT: str = (
    "%(levelname)-8s | "
    "%(asctime)s.%(msecs)03d | "
    "%(async_mode)s | "
    "%(module)s | "
    "%(thread)d | "
    "%(message)s"
)
CONSOLE_DATEFMT: str = "%Y-%m-%d %H:%M:%S"
DEFAULT_THREAD_POOL_WORKERS: int = 2