"""Telegram post publishing."""

from __future__ import annotations

import logging

from telegram import Bot
from telegram.constants import ParseMode
from telegram.error import TelegramError

from tg_stihiru.scraper import PoemDetails

logger = logging.getLogger(__name__)


def _format_caption(poem: PoemDetails) -> str:
    """Format post text with title, author name, and poem URL.

    Args:
        poem: Poem details to format.

    Returns:
        Markdown-formatted caption string.
    """
    title = poem.title.replace("*", "\\*").replace("_", "\\_").replace("`", "\\`")
    author = poem.author_name.replace("*", "\\*").replace("_", "\\_")
    return f"*{title}*\n{author}\n{poem.url}"


async def send_poem(bot: Bot, channel_id: str, poem: PoemDetails) -> None:
    """Send a poem post to a Telegram channel.

    Sends a photo post if the poem has an image, otherwise a text post.

    Args:
        bot: Telegram Bot instance.
        channel_id: Target channel ID or username.
        poem: Poem details to publish.

    Raises:
        TelegramError: If the Telegram API call fails.
    """
    caption = _format_caption(poem)
    try:
        if poem.image_url:
            await bot.send_photo(
                chat_id=channel_id,
                photo=poem.image_url,
                caption=caption,
                parse_mode=ParseMode.MARKDOWN,
            )
            logger.info("Sent photo post: %s", poem.url)
        else:
            await bot.send_message(
                chat_id=channel_id,
                text=caption,
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=False,
            )
            logger.info("Sent text post: %s", poem.url)
    except TelegramError:
        logger.exception("Failed to send poem %s", poem.url)
        raise
