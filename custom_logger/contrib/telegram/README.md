# Telegram Handler

MarkdownV2-formatted Telegram messages with project metadata, emoji-coded log levels, `.log` file attachments for tracebacks, and both sync and async transports.

## `TelegramLoggerConfig`

Immutable dataclass that holds all settings for the Telegram pipeline.

```python
import logging
from custom_logger import TelegramLoggerConfig

config = TelegramLoggerConfig(
    bot_token="123456:ABC-DEF",
    chat_id="-1001234567890",
    project_name="My Project",
    service_name="api",
    environment="production",
    level=logging.ERROR,              # Minimum level (default: ERROR)
    max_message_length=3500,          # Truncate after N chars (default: 3500)
    timeout=10,                       # sendMessage timeout (default: 10)
    document_timeout=15,              # sendDocument timeout (default: 15)
    thread_pool_workers=2,            # Background consumer threads (default: 2)
)
```

### From environment variables

```python
config = TelegramLoggerConfig.from_env()
# Reads: BOT_TOKEN, CHAT_ID, PROJECT_NAME, SERVICE_NAME, ENVIRONMENT, LEVEL, ...

# With a prefix:
config = TelegramLoggerConfig.from_env(prefix="TELEGRAM_LOGGER")
# Reads: TELEGRAM_LOGGER_BOT_TOKEN, TELEGRAM_LOGGER_CHAT_ID, ...
```

## `TelegramHandler`

A single handler that works in both sync and async contexts. It auto-detects whether an asyncio event loop is running:

- **Async context** — dispatches via `asyncio.create_task()` using `AiohttpTelegramTransport`.
- **Sync context** — enqueues to a background daemon thread using `RequestsTelegramTransport`.

Both transports and the background thread are created **lazily** on first use.

```python
import logging
from custom_logger import TelegramHandler, TelegramLoggerConfig

config = TelegramLoggerConfig(
    bot_token="123456:ABC-DEF",
    chat_id="-1001234567890",
    project_name="My Project",
    service_name="api",
    environment="production",
)

handler = TelegramHandler(config=config)
logging.getLogger().addHandler(handler)

# Works in sync code (uses background thread + requests)
logging.error("Something went wrong")

# Works in async code (uses asyncio.create_task + aiohttp)
# async def main():
#     logging.error("Also works here")
```

You can also provide explicit transports:

```python
from custom_logger.telegram import RequestsTelegramTransport, AiohttpTelegramTransport

handler = TelegramHandler(
    config=config,
    transport=RequestsTelegramTransport(),           # sync path
    async_transport=AiohttpTelegramTransport(),      # async path
)
```

## Custom transport

Implement the `TelegramTransport` or `AsyncTelegramTransport` protocol to use your own HTTP client:

```python
from custom_logger import TelegramHandler, TelegramLoggerConfig
from custom_logger.telegram import TelegramTransport

class MyCustomTransport:
    def send_message(self, bot_token, chat_id, text, parse_mode="MarkdownV2", timeout=10):
        ...  # your implementation

    def send_document(self, bot_token, chat_id, document, caption, parse_mode="MarkdownV2", timeout=15):
        ...  # your implementation

handler = TelegramHandler(
    config=TelegramLoggerConfig(bot_token="...", chat_id="..."),
    transport=MyCustomTransport(),
)
```

## `escape_markdown()`

Escape special characters for Telegram MarkdownV2:

```python
from custom_logger import escape_markdown

safe = escape_markdown("Hello *world*! Price: $10.00")
# "Hello \\*world\\*\\! Price: $10\\.00"
```

## Django Integration

Install the extra:

```bash
pip install custom-logger[django]
```

Add `TELEGRAM_LOGGER` to your Django settings:

```python
# settings.py
TELEGRAM_LOGGER = {
    "bot_token": "123456:ABC-DEF",
    "chat_id": "-1001234567890",
    "project_name": "My Django Project",
    "service_name": "web",
    "environment": "production",
    "level": logging.ERROR,
}
```

### Programmatic setup

```python
from custom_logger.contrib.telegram.django import get_telegram_handler_from_settings

handler = get_telegram_handler_from_settings()
logging.getLogger().addHandler(handler)
```

### Django `LOGGING` dict-config

```python
from custom_logger.contrib.telegram.django import get_dictconfig_handler_entry

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "telegram": get_dictconfig_handler_entry(
            bot_token="123456:ABC-DEF",
            chat_id="-1001234567890",
            project_name="My Django Project",
            service_name="web",
            environment="production",
            level="ERROR",
        ),
    },
    "root": {
        "handlers": ["telegram"],
        "level": "WARNING",
    },
}
```

## Pydantic Settings Integration

Install the extra:

```bash
pip install custom-logger[pydantic]
```

Reads configuration from environment variables via `pydantic-settings`:

```python
from custom_logger.contrib.telegram.pydantic import TelegramLoggerSettings
from custom_logger import TelegramHandler, configure_logging

# Reads BOT_TOKEN, CHAT_ID, PROJECT_NAME, etc. from env
settings = TelegramLoggerSettings()
config = settings.to_config()

logger = configure_logging(
    logger_name="my_app",
    handlers=[TelegramHandler(config=config)],
)
```

### With custom env prefix

```python
from pydantic_settings import SettingsConfigDict
from custom_logger.contrib.telegram.pydantic import TelegramLoggerSettings

class MySettings(TelegramLoggerSettings):
    model_config = SettingsConfigDict(env_prefix="TELEGRAM_")

# Reads TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, etc.
settings = MySettings()
```
