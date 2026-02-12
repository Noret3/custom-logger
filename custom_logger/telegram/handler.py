"""Logging handlers that deliver log records to Telegram.

``TelegramHandler`` is a unified handler that auto-detects whether
code is running inside an ``asyncio`` event loop.  In async context it
schedules delivery via ``asyncio.create_task()`` with an async
transport; in sync context it enqueues records to a background daemon
thread with a sync transport.  Both transports and the worker thread
are created **lazily** on first use, so a pure-async app never
instantiates the sync transport or thread and vice-versa.

"""

from __future__ import annotations

import asyncio
import atexit
import io
import logging
import queue
import sys
import threading
from typing import TYPE_CHECKING
from uuid import uuid4

from custom_logger.filters import is_async

from .config import TelegramLoggerConfig
from .formatter import TelegramFormatter
from .transport import AiohttpTelegramTransport, RequestsTelegramTransport

if TYPE_CHECKING:
    from .transport import AsyncTelegramTransport, TelegramTransport

_SENTINEL = object()
_guard = threading.local()


class TelegramHandler(logging.Handler):
    """Unified handler that sends logs to Telegram in both sync and async contexts.

    Auto-detects whether an ``asyncio`` event loop is running:

    * **Async context** — dispatches via ``asyncio.create_task()`` using an
      ``AsyncTelegramTransport`` (defaults to ``AiohttpTelegramTransport``).
    * **Sync context** — enqueues to a background daemon thread using a
      ``TelegramTransport`` (defaults to ``RequestsTelegramTransport``).

    Both transports and the background thread are created **lazily** on
    first use, so a pure-async app never pays for the sync machinery and
    vice-versa.

    Args:
        config: Pre-built configuration object.  When ``None``, keyword
            arguments are forwarded to ``TelegramLoggerConfig``.
        formatter: Custom ``TelegramFormatter``.  A default one is built
            from *config* when not supplied.
        transport: Custom synchronous transport.  Falls back to
            ``RequestsTelegramTransport`` on first sync ``emit()``.
        async_transport: Custom asynchronous transport.  Falls back to
            ``AiohttpTelegramTransport`` on first async ``emit()``.
        **kwargs: Forwarded to ``TelegramLoggerConfig`` when *config*
            is ``None``.
    """

    def __init__(
        self,
        config: TelegramLoggerConfig | None = None,
        *,
        formatter: TelegramFormatter | None = None,
        transport: TelegramTransport | None = None,
        async_transport: AsyncTelegramTransport | None = None,
        **kwargs: object,
    ) -> None:
        if config is not None:
            self._config = config
        else:
            self._config = TelegramLoggerConfig(**kwargs)  # type: ignore[arg-type]

        super().__init__(self._config.level)

        if formatter is None:
            formatter = TelegramFormatter(
                project_name=self._config.project_name,
                service_name=self._config.service_name,
                environment=self._config.environment,
                max_message_length=self._config.max_message_length,
            )

        self._telegram_formatter = formatter
        self.setFormatter(formatter)

        self._transport: TelegramTransport | None = transport
        self._async_transport: AsyncTelegramTransport | None = async_transport

        self._queue: queue.Queue[object] = queue.Queue(
            maxsize=self._config.queue_max_size,
        )
        self._worker: threading.Thread | None = None
        self._worker_lock = threading.Lock()
        self._background_tasks: set[asyncio.Task[None]] = set()

    @property
    def config(self) -> TelegramLoggerConfig:
        """Return the handler's immutable configuration."""
        return self._config

    def _get_transport(self) -> TelegramTransport:
        """Return the sync transport, creating it lazily on first call.

        Returns:
            The synchronous ``TelegramTransport`` instance.
        """
        if self._transport is None:
            self._transport = RequestsTelegramTransport()
        return self._transport

    def _get_async_transport(self) -> AsyncTelegramTransport:
        """Return the async transport, creating it lazily on first call.

        Returns:
            The asynchronous ``AsyncTelegramTransport`` instance.
        """
        if self._async_transport is None:
            self._async_transport = AiohttpTelegramTransport()
        return self._async_transport

    def _ensure_worker(self) -> None:
        """Start the background consumer thread if it hasn't been started yet."""
        if self._worker is not None:
            return
        with self._worker_lock:
            if self._worker is not None:
                return
            self._worker = threading.Thread(target=self._consume, daemon=True)
            self._worker.start()
            atexit.register(self.close)

    def _send(self, message: str, traceback_file: io.BytesIO | None, record: logging.LogRecord) -> None:
        """Dispatch a single message (and optional traceback) via the sync transport.

        Args:
            message: The formatted Telegram message body.
            traceback_file: Optional ``BytesIO`` traceback attachment.
            record: The original log record (used for error reporting).
        """
        try:
            transport = self._get_transport()
            if traceback_file is not None:
                transport.send_document(
                    bot_token=self._config.bot_token,
                    chat_id=self._config.chat_id,
                    document=traceback_file,
                    caption=message,
                    timeout=self._config.document_timeout,
                )
            else:
                transport.send_message(
                    bot_token=self._config.bot_token,
                    chat_id=self._config.chat_id,
                    text=message,
                    timeout=self._config.timeout,
                )
        except Exception:
            self.handleError(record)

    def _consume(self) -> None:
        """Run the background consumer loop until a sentinel is received."""
        _guard.sending = True
        try:
            while True:
                item = self._queue.get()
                if item is _SENTINEL:
                    break
                message, traceback_file, record = item  # type: ignore[misc]
                self._send(message, traceback_file, record)
        finally:
            _guard.sending = False

    async def _async_send(
        self,
        message: str,
        traceback_file: io.BytesIO | None,
        record: logging.LogRecord,
    ) -> None:
        """Send a single message (and optional traceback) via the async transport.

        Args:
            message: The formatted Telegram message body.
            traceback_file: Optional ``BytesIO`` traceback attachment.
            record: The original log record (used for error reporting).
        """
        try:
            transport = self._get_async_transport()
            if traceback_file is not None:
                await transport.send_document(
                    bot_token=self._config.bot_token,
                    chat_id=self._config.chat_id,
                    document=traceback_file,
                    caption=message,
                    timeout=self._config.document_timeout,
                )
            else:
                await transport.send_message(
                    bot_token=self._config.bot_token,
                    chat_id=self._config.chat_id,
                    text=message,
                    timeout=self._config.timeout,
                )
        except Exception:
            self.handleError(record)

    def emit(self, record: logging.LogRecord) -> None:
        """Dispatch a log record via the appropriate transport.

        Auto-detects whether an asyncio event loop is running.  In async
        context, delivery is scheduled via ``asyncio.create_task()``.  In
        sync context, the record is enqueued for the background thread.

        A unique ``log_id`` is stamped onto the record before formatting.
        Re-entrant calls from within the consumer thread are silently
        dropped to prevent infinite recursion.

        Args:
            record: The log record to process.
        """
        if getattr(_guard, "sending", False):
            return
        try:
            record.log_id = str(uuid4())  # type: ignore[attr-defined]
            message = self.format(record)
            traceback_file = self._telegram_formatter.format_traceback_document(record)
            if is_async():
                loop = asyncio.get_running_loop()
                task = loop.create_task(self._async_send(message, traceback_file, record))
                self._background_tasks.add(task)
                task.add_done_callback(self._background_tasks.discard)
            else:
                self._ensure_worker()
                try:
                    self._queue.put_nowait((message, traceback_file, record))
                except queue.Full:
                    sys.stderr.write(
                        "TelegramHandler: queue full — log record dropped\n",
                    )
        except Exception:
            self.handleError(record)

    def close(self) -> None:
        """Shut down both sync and async resources."""
        if self._worker is not None and self._worker.is_alive():
            try:
                self._queue.put(_SENTINEL, block=True, timeout=1)
                self._worker.join(timeout=5)
            except queue.Full:
                sys.stderr.write("TelegramHandler: queue full at exit, forced shutdown\n")

        if self._async_transport is not None:
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(self._async_transport.close())  # type: ignore[union-attr]
            except (RuntimeError, AttributeError):
                pass

        super().close()
