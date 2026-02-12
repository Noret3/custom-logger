"""Telegram logging subpackage.

Re-exports all public Telegram symbols so they can be imported from
``custom_logger.telegram`` directly.
"""

from .config import TelegramLoggerConfig
from .constants import (
    DEFAULT_DOCUMENT_TIMEOUT,
    DEFAULT_MAX_MESSAGE_LENGTH,
    DEFAULT_TIMEOUT,
    EMOJI_MAP,
    ESCAPE_CHARS,
    TELEGRAM_BASE_URL,
    ParseMode,
)
from .formatter import TelegramFormatter, escape_markdown
from .handler import TelegramHandler
from .transport import (
    AiohttpTelegramTransport,
    AsyncTelegramTransport,
    RequestsTelegramTransport,
    TelegramTransport,
)

__all__ = [
    "TelegramLoggerConfig",
    "TelegramFormatter",
    "TelegramHandler",
    "TelegramTransport",
    "AsyncTelegramTransport",
    "RequestsTelegramTransport",
    "AiohttpTelegramTransport",
    "escape_markdown",
    "ParseMode",
    "TELEGRAM_BASE_URL",
    "ESCAPE_CHARS",
    "EMOJI_MAP",
    "DEFAULT_TIMEOUT",
    "DEFAULT_DOCUMENT_TIMEOUT",
    "DEFAULT_MAX_MESSAGE_LENGTH",
]
