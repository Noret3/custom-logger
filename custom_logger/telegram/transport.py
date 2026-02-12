"""Transport layer for delivering messages via the Telegram Bot API.

Defines the ``TelegramTransport`` and ``AsyncTelegramTransport`` protocols,
and ships two concrete implementations: ``RequestsTelegramTransport``
(synchronous, uses ``requests``) and ``AiohttpTelegramTransport``
(asynchronous, uses ``aiohttp``).

Both third-party libraries are imported lazily so the package can be
installed with zero hard dependencies.
"""

from __future__ import annotations

import io
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from .constants import (
    DEFAULT_DOCUMENT_TIMEOUT,
    DEFAULT_TIMEOUT,
    TELEGRAM_BASE_URL,
    ParseMode,
)

if TYPE_CHECKING:
    import aiohttp


@runtime_checkable
class TelegramTransport(Protocol):
    """Protocol for synchronous Telegram transports.

    Any class implementing ``send_message`` and ``send_document`` with
    matching signatures satisfies this protocol.
    """

    def send_message(
        self,
        bot_token: str,
        chat_id: str,
        text: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Send a text message to a Telegram chat.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            text: Message body.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.
        """
        ...

    def send_document(
        self,
        bot_token: str,
        chat_id: str,
        document: io.BytesIO,
        caption: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_DOCUMENT_TIMEOUT,
    ) -> None:
        """Send a document (file) to a Telegram chat.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            document: File-like object to upload.
            caption: Message caption.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.
        """
        ...


@runtime_checkable
class AsyncTelegramTransport(Protocol):
    """Protocol for asynchronous Telegram transports.

    Mirrors ``TelegramTransport`` but with ``async`` method signatures.
    """

    async def send_message(
        self,
        bot_token: str,
        chat_id: str,
        text: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Send a text message to a Telegram chat asynchronously.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            text: Message body.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.
        """
        ...

    async def send_document(
        self,
        bot_token: str,
        chat_id: str,
        document: io.BytesIO,
        caption: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_DOCUMENT_TIMEOUT,
    ) -> None:
        """Send a document (file) to a Telegram chat asynchronously.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            document: File-like object to upload.
            caption: Message caption.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.
        """
        ...


class RequestsTelegramTransport:
    """Synchronous transport using the ``requests`` library.

    ``requests`` is imported lazily inside each method so the package
    can be installed without it as a hard dependency.
    """

    def send_message(
        self,
        bot_token: str,
        chat_id: str,
        text: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Send a text message via the Telegram Bot API.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            text: Message body.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.

        Raises:
            requests.HTTPError: If the API returns a non-2xx status.
        """
        import requests

        url = f"{TELEGRAM_BASE_URL.format(token=bot_token)}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
        }
        response = requests.post(url, data=payload, timeout=timeout)
        response.raise_for_status()

    def send_document(
        self,
        bot_token: str,
        chat_id: str,
        document: io.BytesIO,
        caption: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_DOCUMENT_TIMEOUT,
    ) -> None:
        """Send a document via the Telegram Bot API.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            document: File-like object to upload.
            caption: Message caption.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.

        Raises:
            requests.HTTPError: If the API returns a non-2xx status.
        """
        import requests

        url = f"{TELEGRAM_BASE_URL.format(token=bot_token)}/sendDocument"
        document.seek(0)
        files = {"document": (document.name, document, "text/plain")}
        data = {
            "chat_id": chat_id,
            "caption": caption,
            "parse_mode": parse_mode,
        }
        response = requests.post(url, data=data, files=files, timeout=timeout)
        response.raise_for_status()


class AiohttpTelegramTransport:
    """Asynchronous transport using the ``aiohttp`` library.

    ``aiohttp`` is imported lazily so the package can be installed
    without it as a hard dependency.  The import only happens when
    methods on this class are actually called.
    """

    def __init__(self) -> None:
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Return the shared ``aiohttp.ClientSession``, creating one if needed.

        Returns:
            An open ``aiohttp.ClientSession`` instance.
        """
        import aiohttp as _aiohttp

        if self._session is None or self._session.closed:
            connector = _aiohttp.TCPConnector(limit=10)
            self._session = _aiohttp.ClientSession(connector=connector)
        return self._session

    async def close(self) -> None:
        """Close the underlying HTTP session if it is still open."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def send_message(
        self,
        bot_token: str,
        chat_id: str,
        text: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Send a text message via the Telegram Bot API asynchronously.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            text: Message body.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.

        Raises:
            aiohttp.ClientResponseError: If the API returns a non-2xx status.
        """
        import aiohttp as _aiohttp

        session = await self._get_session()
        url = f"{TELEGRAM_BASE_URL.format(token=bot_token)}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
        }
        async with session.post(
            url, data=payload, timeout=_aiohttp.ClientTimeout(total=timeout)
        ) as response:
            response.raise_for_status()

    async def send_document(
        self,
        bot_token: str,
        chat_id: str,
        document: io.BytesIO,
        caption: str,
        parse_mode: str = ParseMode.MARKDOWN_V2,
        timeout: int = DEFAULT_DOCUMENT_TIMEOUT,
    ) -> None:
        """Send a document via the Telegram Bot API asynchronously.

        Args:
            bot_token: Telegram Bot API token.
            chat_id: Target chat ID.
            document: File-like object to upload.
            caption: Message caption.
            parse_mode: Telegram parse mode.
            timeout: HTTP request timeout in seconds.

        Raises:
            aiohttp.ClientResponseError: If the API returns a non-2xx status.
        """
        import aiohttp as _aiohttp

        session = await self._get_session()
        url = f"{TELEGRAM_BASE_URL.format(token=bot_token)}/sendDocument"
        document.seek(0)
        data = _aiohttp.FormData()
        data.add_field("chat_id", chat_id)
        data.add_field("caption", caption)
        data.add_field("parse_mode", parse_mode)
        data.add_field(
            "document", document, filename=document.name, content_type="text/plain"
        )
        async with session.post(
            url, data=data, timeout=_aiohttp.ClientTimeout(total=timeout)
        ) as response:
            response.raise_for_status()
