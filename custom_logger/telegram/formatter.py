"""Formatters for Telegram log output.

Provides ``TelegramFormatter`` which renders structured MarkdownV2 messages
for the Telegram Bot API, and a standalone ``escape_markdown`` helper.
"""

import io
import logging
import traceback
from datetime import datetime

from .constants import EMOJI_MAP, ESCAPE_CHARS


def escape_markdown(text: str) -> str:
    """Escape special characters for Telegram MarkdownV2 formatting.

    Args:
        text: The raw text to escape.

    Returns:
        The escaped string safe for MarkdownV2 parse mode.
    """
    if not text:
        return ""
    for char in ESCAPE_CHARS:
        text = text.replace(char, f'\\{char}')
    return text


class TelegramFormatter(logging.Formatter):
    """Formatter that produces MarkdownV2 messages for Telegram.

    Each log record is rendered as a rich message with emoji, metadata
    fields (project, service, environment, location) and the log body.
    Messages exceeding ``max_message_length`` are truncated.

    Args:
        project_name: Human-readable project name.
        service_name: Human-readable service name.
        environment: Deployment environment label.
        max_message_length: Maximum characters before truncation.
    """

    def __init__(
        self,
        *,
        project_name: str = "",
        service_name: str = "",
        environment: str = "",
        max_message_length: int = 3500,
    ) -> None:
        super().__init__()
        self.project_name = project_name
        self.service_name = service_name
        self.environment = environment
        self.max_message_length = max_message_length

    def format(self, record: logging.LogRecord) -> str:
        """Format a log record into a Telegram MarkdownV2 message.

        Args:
            record: The log record to format.

        Returns:
            A MarkdownV2-safe string ready to be sent via the Telegram API.
        """
        log_id = getattr(record, "log_id", "")
        emoji = EMOJI_MAP.get(record.levelno, '\U0001f4dd')
        timestamp = (
            f"{datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')}"
            f".{int(record.msecs):03d}"
        )

        safe_project = escape_markdown(self.project_name)
        safe_service = escape_markdown(self.service_name)
        safe_env = escape_markdown(self.environment)
        safe_path = escape_markdown(record.pathname)
        safe_func = escape_markdown(record.funcName)
        safe_level = escape_markdown(record.levelname)

        safe_message = escape_markdown(record.getMessage())
        formatted_message = f"```\n{safe_message}\n```" if safe_message else ""

        message = (
            f"{emoji} *{safe_level}*\n\n"
            f"*\U0001f3f7 Project:* {safe_project}\n"
            f"*\u2699\ufe0f Service:* {safe_service}\n"
            f"*\U0001f30d Environment:* {safe_env}\n"
            f"*\U0001f550 Time:* {escape_markdown(timestamp)}\n"
            f"*\U0001f194 Log ID:* `{log_id}`\n"
            f"*\U0001f4cd Location:* {safe_path}:{record.lineno}\n"
            f"*\U0001f527 Function:* {safe_func}\n\n"
            f"*\U0001f4ac Message:*\n{formatted_message}"
        )

        if len(message) > self.max_message_length:
            message = message[:self.max_message_length] + "..."
        return message

    def format_traceback_document(
        self,
        record: logging.LogRecord,
    ) -> io.BytesIO | None:
        """Build a ``.log`` file attachment containing the full traceback.

        Args:
            record: The log record that may contain exception info.

        Returns:
            A ``BytesIO`` file object with the traceback content, or ``None``
            if the record has no exception information.
        """
        if not record.exc_info:
            return None

        log_id = getattr(record, "log_id", "")
        tb_text = ''.join(traceback.format_exception(*record.exc_info))
        content = (
            f"Project: {self.project_name}\n"
            f"Service: {self.service_name}\n"
            f"Environment: {self.environment}\n"
            f"Log ID: {log_id}\n"
            f"Time: {datetime.fromtimestamp(record.created).isoformat()}\n"
            f"Level: {record.levelname}\n"
            f"Location: {record.pathname}:{record.lineno}\n"
            f"Function: {record.funcName}\n\n"
            f"Message: {record.getMessage()}\n\n"
            f"{'=' * 80}\nTRACEBACK\n{'=' * 80}\n\n{tb_text}"
        )

        file_obj = io.BytesIO(content.encode('utf-8'))
        file_obj.name = f"{log_id}.log"
        return file_obj
