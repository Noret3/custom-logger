"""Log filters for detecting and tagging async execution context.

Provides ``is_async`` for checking whether code is running inside an
``asyncio`` event loop, and ``AsyncModeFilter`` which stamps each log
record with an ``async_mode`` attribute (``"ASYNC"`` or ``"SYNC"``).
"""

import asyncio
import logging


def is_async() -> bool:
    """Check whether an asyncio event loop is currently running.

    Returns:
        ``True`` if called from within a running event loop, ``False``
        otherwise.
    """
    try:
        asyncio.get_running_loop()
        return True
    except RuntimeError:
        return False


class AsyncModeFilter(logging.Filter):
    """Filter that adds an ``async_mode`` attribute to every log record.

    The attribute is set to ``"ASYNC"`` when an asyncio event loop is
    running, and ``"SYNC"`` otherwise.  This is consumed by the default
    console format string.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        """Stamp the record and always return ``True`` (never drops records).

        Args:
            record: The log record to annotate.

        Returns:
            Always ``True``.
        """
        record.async_mode = "ASYNC" if is_async() else "SYNC"  # type: ignore[attr-defined]
        return True
