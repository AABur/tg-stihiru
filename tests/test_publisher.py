"""Tests for Telegram post formatting and publishing."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from tg_stihiru.publisher import _format_caption, send_poem
from tg_stihiru.scraper import PoemDetails


def make_poem(image_url: str | None = None) -> PoemDetails:
    return PoemDetails(
        url="https://stihi.ru/2026/01/01/1",
        title="Test Poem",
        author_name="Test Author",
        image_url=image_url,
    )


def test_format_caption_basic():
    """Caption includes bold title, author, and URL."""
    caption = _format_caption(make_poem())
    assert "*Test Poem*" in caption
    assert "Test Author" in caption
    assert "https://stihi.ru/2026/01/01/1" in caption


def test_format_caption_escapes_markdown_in_title():
    """Asterisks and underscores in title are escaped."""
    poem = PoemDetails(
        url="https://stihi.ru/1",
        title="A*B_C",
        author_name="Author",
    )
    caption = _format_caption(poem)
    assert "\\*" in caption
    assert "\\_" in caption


@pytest.mark.asyncio
async def test_send_poem_text_when_no_image():
    """send_poem calls send_message when there is no image."""
    bot = MagicMock()
    bot.send_message = AsyncMock()
    bot.send_photo = AsyncMock()

    await send_poem(bot, "@channel", make_poem(image_url=None))

    bot.send_message.assert_awaited_once()
    bot.send_photo.assert_not_awaited()


@pytest.mark.asyncio
async def test_send_poem_photo_when_image_present():
    """send_poem calls send_photo when the poem has an image URL."""
    bot = MagicMock()
    bot.send_message = AsyncMock()
    bot.send_photo = AsyncMock()

    await send_poem(bot, "@channel", make_poem(image_url="https://example.com/img.jpg"))

    bot.send_photo.assert_awaited_once()
    bot.send_message.assert_not_awaited()
