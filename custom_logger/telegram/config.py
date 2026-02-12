"""Configuration dataclass for the Telegram logger.

Provides ``TelegramLoggerConfig``, an immutable dataclass that holds every
setting required by the handler, formatter and transport layers.  A
``from_env`` class method is included for building the config directly from
environment variables.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from custom_logger.constants import DEFAULT_THREAD_POOL_WORKERS

from .constants import (
    DEFAULT_DOCUMENT_TIMEOUT,
    DEFAULT_MAX_MESSAGE_LENGTH,
    DEFAULT_QUEUE_MAX_SIZE,
    DEFAULT_TIMEOUT,
)


@dataclass(frozen=True, slots=True)
class TelegramLoggerConfig:
    """Immutable configuration for the Telegram logging pipeline.

    Args:
        bot_token: Telegram Bot API token.
        chat_id: Target chat / channel ID.
        project_name: Human-readable project name shown in messages.
        service_name: Human-readable service name shown in messages.
        environment: Deployment environment (e.g. ``"production"``).
        level: Minimum log level that triggers Telegram delivery.
        max_message_length: Maximum characters before a message is truncated.
        timeout: HTTP timeout in seconds for ``sendMessage`` calls.
        document_timeout: HTTP timeout in seconds for ``sendDocument`` calls.
        thread_pool_workers: Number of background consumer threads.
        queue_max_size: Maximum number of log records buffered in the
            sync dispatch queue.  When the queue is full new records are
            dropped to prevent unbounded memory growth.
    """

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

    @classmethod
    def from_env(cls, prefix: str = "") -> TelegramLoggerConfig:
        """Build a config instance from environment variables.

        When *prefix* is empty (the default), plain variable names are
        used (``BOT_TOKEN``, ``CHAT_ID``, etc.).  When a prefix is given
        the variables are expected as ``{prefix}_BOT_TOKEN``, etc.

        Required variables (will raise ``KeyError`` if missing):
            - ``BOT_TOKEN`` / ``{prefix}_BOT_TOKEN``
            - ``CHAT_ID`` / ``{prefix}_CHAT_ID``

        Optional variables (fall back to dataclass defaults):
            - ``PROJECT_NAME`` / ``{prefix}_PROJECT_NAME``
            - ``SERVICE_NAME`` / ``{prefix}_SERVICE_NAME``
            - ``ENVIRONMENT`` / ``{prefix}_ENVIRONMENT``
            - ``LEVEL`` / ``{prefix}_LEVEL``  (int or standard level name)
            - ``MAX_MESSAGE_LENGTH`` / ``{prefix}_MAX_MESSAGE_LENGTH``
            - ``TIMEOUT`` / ``{prefix}_TIMEOUT``
            - ``DOCUMENT_TIMEOUT`` / ``{prefix}_DOCUMENT_TIMEOUT``
            - ``QUEUE_MAX_SIZE`` / ``{prefix}_QUEUE_MAX_SIZE``

        Args:
            prefix: Environment variable prefix.  Defaults to ``""``,
                meaning no prefix.  Pass e.g. ``"TELEGRAM_LOGGER"`` to
                namespace the variables.

        Returns:
            A fully populated ``TelegramLoggerConfig`` instance.

        Raises:
            KeyError: If a required environment variable is not set.
        """
        _prefix = f"{prefix}_" if prefix else ""

        def _env(name: str) -> str | None:
            return os.environ.get(f"{_prefix}{name}")

        bot_token = os.environ[f"{_prefix}BOT_TOKEN"]
        chat_id = os.environ[f"{_prefix}CHAT_ID"]

        raw_level = _env("LEVEL")
        if raw_level is not None:
            level = int(raw_level) if raw_level.isdigit() else logging.getLevelName(raw_level.upper())
        else:
            level = logging.ERROR

        return cls(
            bot_token=bot_token,
            chat_id=chat_id,
            project_name=_env("PROJECT_NAME") or "",
            service_name=_env("SERVICE_NAME") or "",
            environment=_env("ENVIRONMENT") or "",
            level=level,
            max_message_length=int(_env("MAX_MESSAGE_LENGTH") or DEFAULT_MAX_MESSAGE_LENGTH),
            timeout=int(_env("TIMEOUT") or DEFAULT_TIMEOUT),
            document_timeout=int(_env("DOCUMENT_TIMEOUT") or DEFAULT_DOCUMENT_TIMEOUT),
            queue_max_size=int(_env("QUEUE_MAX_SIZE") or DEFAULT_QUEUE_MAX_SIZE),
        )
