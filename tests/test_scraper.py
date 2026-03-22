"""Tests for stihi.ru scraper with mocked HTTP responses."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from tg_stihiru.scraper import get_author_poems, get_poem_details

_ASYNC_CLIENT = "tg_stihiru.scraper.httpx.AsyncClient"


def _html(body: str, encoding: str = "windows-1251") -> bytes:
    """Wrap body in minimal HTML and encode."""
    return f"<html><body>{body}</body></html>".encode(encoding)


def _mock_response(content: bytes) -> MagicMock:
    response = MagicMock()
    response.content = content
    response.raise_for_status = MagicMock()
    return response


def _make_client(response: MagicMock) -> MagicMock:
    """Return a mock async context manager that yields a client with .get()."""
    client = AsyncMock()
    client.get = AsyncMock(return_value=response)
    cm = AsyncMock()
    cm.__aenter__ = AsyncMock(return_value=client)
    cm.__aexit__ = AsyncMock(return_value=False)
    return cm


AUTHOR_HTML = """
<ul>
  <li><a class="poemlink" href="/2026/01/01/1">First Poem</a></li>
  <li><a class="poemlink" href="/2026/01/01/2">Second Poem</a></li>
</ul>
"""

POEM_HTML = """
<h1>My Poem Title</h1>
<div class="titleauthor"><a href="/avtor/author1">Poet Name</a></div>
<meta property="og:image" content="https://img.stihi.ru/photo/author1.jpg" />
"""

POEM_HTML_NO_IMAGE = """
<h1>Poem Without Image</h1>
<div class="titleauthor"><a href="/avtor/author1">Poet Name</a></div>
"""


@pytest.mark.asyncio
async def test_get_author_poems_returns_list():
    """get_author_poems parses poemlink anchors from author page."""
    response = _mock_response(_html(AUTHOR_HTML))
    with patch(_ASYNC_CLIENT, return_value=_make_client(response)):
        poems = await get_author_poems("author1")

    assert len(poems) == 2
    assert poems[0].title == "First Poem"
    assert poems[0].url == "https://stihi.ru/2026/01/01/1"
    assert poems[1].title == "Second Poem"


@pytest.mark.asyncio
async def test_get_author_poems_empty_page():
    """Empty author page returns empty list without error."""
    response = _mock_response(_html("<p>no poems here</p>"))
    with patch(_ASYNC_CLIENT, return_value=_make_client(response)):
        poems = await get_author_poems("unknown")

    assert poems == []


@pytest.mark.asyncio
async def test_get_poem_details_with_image():
    """get_poem_details extracts title, author, and og:image."""
    response = _mock_response(_html(POEM_HTML))
    with patch(_ASYNC_CLIENT, return_value=_make_client(response)):
        details = await get_poem_details("https://stihi.ru/2026/01/01/1")

    assert details.title == "My Poem Title"
    assert details.author_name == "Poet Name"
    assert details.image_url == "https://img.stihi.ru/photo/author1.jpg"


@pytest.mark.asyncio
async def test_get_poem_details_no_image():
    """get_poem_details sets image_url to None when og:image is absent."""
    response = _mock_response(_html(POEM_HTML_NO_IMAGE))
    with patch(_ASYNC_CLIENT, return_value=_make_client(response)):
        details = await get_poem_details("https://stihi.ru/2026/01/01/2")

    assert details.title == "Poem Without Image"
    assert details.image_url is None


@pytest.mark.asyncio
async def test_get_poem_details_fallback_title():
    """get_poem_details uses fallback title when h1 is missing."""
    response = _mock_response(_html("<p>no h1 here</p>"))
    with patch(_ASYNC_CLIENT, return_value=_make_client(response)):
        details = await get_poem_details("https://stihi.ru/2026/01/01/3")

    assert details.title == "Без названия"
    assert details.author_name == "Неизвестный автор"
