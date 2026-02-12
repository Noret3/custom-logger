# custom-logger

A pluggable Python logging toolkit with rich Telegram integration. Ships a one-call `configure_logging()` setup, MarkdownV2-formatted Telegram messages with emoji, automatic traceback file attachments, and both sync and async handlers — all with zero hard dependencies.

## Features

- **One-call setup** — `configure_logging()` wires console output, custom handlers, and per-logger overrides in a single call.
- **Telegram handler** — MarkdownV2-formatted messages with project metadata, emoji-coded log levels, and `.log` file attachments for tracebacks.
- **Unified handler** — `TelegramHandler` auto-detects sync/async context and dispatches via the appropriate transport. No extra threads in async-only apps, no event loop needed in sync apps.
- **Lazy initialization** — transports and the background worker thread are created on first use, so you only pay for what you use.
- **Pluggable transports** — swap `RequestsTelegramTransport` / `AiohttpTelegramTransport` or implement your own via the `TelegramTransport` / `AsyncTelegramTransport` protocols.
- **Django & Pydantic integrations** — optional contrib modules for Django `LOGGING` dict-config and `pydantic-settings`.
- **Zero hard dependencies** — `requests`, `aiohttp`, `django`, and `pydantic-settings` are all optional extras.

## Installation

### Using pip

```bash
pip install custom-logger
```

### Using poetry

```bash
poetry add custom-logger
```

### Using uv

```bash
uv add custom-logger
```

### Extras

Install only the extras you need:

```bash
# Sync Telegram transport (requests)
pip install custom-logger[requests]

# Async Telegram transport (aiohttp)
pip install custom-logger[async]

# Django integration
pip install custom-logger[django]

# Pydantic-settings integration
pip install custom-logger[pydantic]

# Everything
pip install custom-logger[all]
```

## Quick Start

### Console-only logging

```python
from custom_logger import configure_logging

logger = configure_logging(logger_name="my_app", log_level="DEBUG")

logger.info("Application started")
logger.error("Something went wrong")
```

### Console + Telegram logging

```python
from custom_logger import configure_logging, TelegramHandler, TelegramLoggerConfig

telegram_config = TelegramLoggerConfig(
    bot_token="123456:ABC-DEF",
    chat_id="-1001234567890",
    project_name="My Project",
    service_name="api",
    environment="production",
)

logger = configure_logging(
    logger_name="my_app",
    log_level="DEBUG",
    handlers=[TelegramHandler(config=telegram_config)],
)

logger.error("This will appear in both console and Telegram")
```

## Usage

### `configure_logging()`

The main entry point. Sets up the root logger with a pre-formatted console handler and attaches any additional handlers you pass in.

```python
from custom_logger import configure_logging

logger = configure_logging(
    logger_name="my_app",             # Name of the primary logger
    log_level="INFO",                 # Level for primary + extra loggers
    extra_logger_names=["celery"],    # Additional loggers to set to log_level
    handlers=[...],                   # Any logging.Handler instances
    logger_overrides={                # Fine-grained per-logger levels
        "httpx": logging.WARNING,
        "sqlalchemy.engine": logging.INFO,
    },
)
```

### Handler-specific documentation

For Telegram handler docs (configuration, transports, Django & Pydantic integrations) see [`contrib/telegram/README.md`](custom_logger/contrib/telegram/README.md).

## Requirements

- Python 3.12+

### Optional dependencies

| Extra | Package | Used by |
|-------|---------|---------|
| `requests` | `requests >= 2.32` | `RequestsTelegramTransport` |
| `async` | `aiohttp >= 3.9` | `AiohttpTelegramTransport` |
| `django` | `django >= 5.0` | `contrib.telegram.django` |
| `pydantic` | `pydantic-settings >= 2.0` | `contrib.telegram.pydantic` |

## License

See [LICENSE](LICENSE) for details.
