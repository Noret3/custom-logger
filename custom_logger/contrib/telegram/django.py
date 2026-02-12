"""Django integration helpers for the Telegram logger.

Reads the ``TELEGRAM_LOGGER`` dictionary from Django settings and
provides convenience functions for both programmatic and ``LOGGING``
dict-config usage.
"""

from __future__ import annotations

import logging
from typing import Any

from custom_logger.telegram.config import TelegramLoggerConfig
from custom_logger.telegram.handler import TelegramHandler


def get_telegram_handler_from_settings() -> TelegramHandler:
    """Build a ``TelegramHandler`` from the Django ``TELEGRAM_LOGGER`` setting.

    Expects ``django.conf.settings.TELEGRAM_LOGGER`` to be a dictionary
    with at least ``bot_token`` and ``chat_id`` keys.

    Returns:
        A ready-to-use ``TelegramHandler`` instance.

    Raises:
        AttributeError: If ``TELEGRAM_LOGGER`` is not defined in settings.
        KeyError: If required keys are missing from the settings dict.
    """
    from django.conf import settings

    cfg: dict[str, Any] = getattr(settings, "TELEGRAM_LOGGER", None)
    if cfg is None:
        raise AttributeError(
            "Django settings must define a 'TELEGRAM_LOGGER' dictionary "
            "with at least 'bot_token' and 'chat_id' keys."
        )
    config = TelegramLoggerConfig(
        bot_token=cfg["bot_token"],
        chat_id=cfg["chat_id"],
        project_name=cfg.get("project_name", ""),
        service_name=cfg.get("service_name", ""),
        environment=cfg.get("environment", ""),
        level=cfg.get("level", logging.ERROR),
    )
    return TelegramHandler(config=config)


def get_dictconfig_handler_entry(
    *,
    bot_token: str,
    chat_id: str,
    project_name: str = "",
    service_name: str = "",
    environment: str = "",
    level: str = "ERROR",
) -> dict[str, Any]:
    """Return a handler entry suitable for Django's ``LOGGING`` dict-config.

    The returned dictionary can be placed directly under
    ``LOGGING["handlers"]`` in a Django settings module.

    Args:
        bot_token: Telegram Bot API token.
        chat_id: Target chat / channel ID.
        project_name: Human-readable project name.
        service_name: Human-readable service name.
        environment: Deployment environment label.
        level: Minimum log level name (e.g. ``"ERROR"``).

    Returns:
        A dictionary conforming to Python's ``logging.config.dictConfig``
        handler schema.
    """
    return {
        "class": "custom_logger.telegram.handler.TelegramHandler",
        "level": level,
        "bot_token": bot_token,
        "chat_id": chat_id,
        "project_name": project_name,
        "service_name": service_name,
        "environment": environment,
    }
