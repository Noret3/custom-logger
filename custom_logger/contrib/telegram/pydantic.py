"""Pydantic-settings bridge for the Telegram logger.

Provides ``TelegramLoggerSettings``, a ``pydantic-settings`` model that
reads configuration from environment variables (``BOT_TOKEN``,
``CHAT_ID``, etc.) and converts it into a ``TelegramLoggerConfig``
dataclass via ``to_config()``.

By default no prefix is used so the env vars are plain names.  Subclass
and override ``model_config`` to add a prefix if needed.

``pydantic-settings`` is imported lazily — the module only fails at
import time if the library is not installed.
"""

from __future__ import annotations

import logging

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError as exc:
    raise ImportError(
        "pydantic-settings is required for custom_logger.contrib.telegram.pydantic. "
        "Install it with: pip install custom-logger[pydantic]"
    ) from exc

from custom_logger.constants import DEFAULT_THREAD_POOL_WORKERS
from custom_logger.telegram.config import TelegramLoggerConfig
from custom_logger.telegram.constants import (
    DEFAULT_DOCUMENT_TIMEOUT,
    DEFAULT_MAX_MESSAGE_LENGTH,
    DEFAULT_QUEUE_MAX_SIZE,
    DEFAULT_TIMEOUT,
)


class TelegramLoggerSettings(BaseSettings):
    """Pydantic-settings model that mirrors ``TelegramLoggerConfig``.

    By default no env prefix is used — variables are read as
    ``BOT_TOKEN``, ``CHAT_ID``, etc.  To namespace them, subclass and
    set ``model_config = SettingsConfigDict(env_prefix="MY_PREFIX_")``.

    Attributes:
        bot_token: Telegram Bot API token.
        chat_id: Target chat / channel ID.
        project_name: Human-readable project name.
        service_name: Human-readable service name.
        environment: Deployment environment label.
        level: Minimum log level (int or standard name).
        max_message_length: Maximum characters before truncation.
        timeout: HTTP timeout for ``sendMessage`` calls.
        document_timeout: HTTP timeout for ``sendDocument`` calls.
        thread_pool_workers: Number of background consumer threads.
        queue_max_size: Maximum number of log records buffered in the
            sync dispatch queue.
    """

    model_config = SettingsConfigDict(env_prefix="")

    bot_token: str
    chat_id: str
    project_name: str = ""
    service_name: str = ""
    environment: str = ""
    level: int = logging.ERROR
    max_message_length: int = DEFAULT_MAX_MESSAGE_LENGTH
    timeout: int = DEFAULT_TIMEOUT
    document_timeout: int = DEFAULT_DOCUMENT_TIMEOUT
    thread_pool_workers: int = DEFAULT_THREAD_POOL_WORKERS
    queue_max_size: int = DEFAULT_QUEUE_MAX_SIZE

    def to_config(self) -> TelegramLoggerConfig:
        """Convert this settings instance into a frozen ``TelegramLoggerConfig``.

        Returns:
            An immutable ``TelegramLoggerConfig`` dataclass populated from
            the current field values.
        """
        return TelegramLoggerConfig(
            bot_token=self.bot_token,
            chat_id=self.chat_id,
            project_name=self.project_name,
            service_name=self.service_name,
            environment=self.environment,
            level=self.level,
            max_message_length=self.max_message_length,
            timeout=self.timeout,
            document_timeout=self.document_timeout,
            thread_pool_workers=self.thread_pool_workers,
            queue_max_size=self.queue_max_size,
        )
