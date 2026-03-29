"""Poem selection logic: author rotation and new/unpublished poem picking."""

from __future__ import annotations

import logging
import random

from tg_stihiru import scraper as _scraper
from tg_stihiru.config import Config
from tg_stihiru.scraper import PoemDetails
from tg_stihiru.storage import AuthorState, State

logger = logging.getLogger(__name__)


async def select_next_poem(config: Config, state: State) -> tuple[PoemDetails, str]:
    """Select the next poem to publish and advance author rotation.

    Selection priority:
    1. The newest poem not yet in our known set (genuinely new on the site).
    2. Random from all poems not yet published.
    3. If all poems are published: reset history and pick randomly.

    The author index in state is advanced after each call.

    Args:
        config: Bot configuration.
        state: Mutable global state (modified in place).

    Returns:
        Tuple of (PoemDetails, author_slug).

    Raises:
        RuntimeError: If no poems are found for the current author.
    """
    if state.author_index >= len(config.authors):
        logger.warning(
            "author_index %d out of range (authors: %d), resetting to 0",
            state.author_index,
            len(config.authors),
        )
        state.author_index = 0
    author_slug = config.authors[state.author_index]
    logger.info("Selecting poem for author: %s", author_slug)

    current_poems = await _scraper.get_author_poems(author_slug)
    if not current_poems:
        raise RuntimeError(f"No poems found for author: {author_slug}")

    if author_slug not in state.authors:
        state.authors[author_slug] = AuthorState()
    author_state = state.authors[author_slug]

    current_urls = [p.url for p in current_poems]
    new_urls = [u for u in current_urls if u not in author_state.known_poems]
    author_state.known_poems = current_urls

    unpublished = [u for u in current_urls if u not in author_state.published]
    if not unpublished:
        logger.info("All poems published for %s, resetting history", author_slug)
        author_state.published = []
        unpublished = list(current_urls)

    if new_urls and new_urls[0] in unpublished:
        chosen_url = new_urls[0]
        logger.info("Picking newest new poem: %s", chosen_url)
    else:
        chosen_url = random.choice(unpublished)
        logger.info("Picking random unpublished poem: %s", chosen_url)

    author_state.published.append(chosen_url)
    state.author_index = (state.author_index + 1) % len(config.authors)

    details = await _scraper.get_poem_details(chosen_url)
    return details, author_slug
