"""Telegram-specific contrib helpers.

Re-exports public symbols from the Django and Pydantic integration
modules so that callers can import directly from
``custom_logger.contrib.telegram``.
"""

from custom_logger.contrib.telegram.django import (
    get_dictconfig_handler_entry,
    get_telegram_handler_from_settings,
)

__all__ = [
    "get_dictconfig_handler_entry",
    "get_telegram_handler_from_settings",
]

try:
    from custom_logger.contrib.telegram.pydantic import TelegramLoggerSettings

    __all__ += ["TelegramLoggerSettings"]
except ImportError:
    pass
