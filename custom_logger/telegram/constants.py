"""Telegram-specific constants for the custom_logger package.

Centralises Telegram Bot API values, escape characters, emoji mappings,
and default timeouts used by the Telegram logging pipeline.
"""

import logging
from enum import StrEnum


class ParseMode(StrEnum):
    """Telegram Bot API ``parse_mode`` values.

    Attributes:
        MARKDOWN_V2: MarkdownV2 formatting (recommended).
        HTML: HTML formatting.
        MARKDOWN: Legacy Markdown formatting.
    """

    MARKDOWN_V2 = "MarkdownV2"
    HTML = "HTML"
    MARKDOWN = "Markdown"


TELEGRAM_BASE_URL: str = "https://api.telegram.org/bot{token}"
ESCAPE_CHARS: str = r'_*[]()~`>#+-=|{}.!'
EMOJI_MAP: dict[int, str] = {
    logging.DEBUG: "\U0001f50d",
    logging.INFO: "\u2139\ufe0f",
    logging.WARNING: "\u26a0\ufe0f",
    logging.ERROR: "\u274c",
    logging.CRITICAL: "\U0001f525",
}
DEFAULT_TIMEOUT: int = 10
DEFAULT_DOCUMENT_TIMEOUT: int = 15
DEFAULT_MAX_MESSAGE_LENGTH: int = 3500
DEFAULT_QUEUE_MAX_SIZE: int = 10_000
