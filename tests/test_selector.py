"""Tests for poem selection logic: author rotation, poem picking, history reset."""

from __future__ import annotations

from datetime import time

import pytest

import tg_stihiru.scraper as scraper_module
from tg_stihiru.config import Config
from tg_stihiru.scraper import PoemDetails, PoemInfo
from tg_stihiru.selector import select_next_poem
from tg_stihiru.storage import AuthorState, State


def make_config(authors: list[str] | None = None) -> Config:
    return Config(
        token="test",
        channel_id="@test",
        time_zone="Europe/Moscow",
        start_time=time(9, 0),
        end_time=time(21, 0),
        interval_hours=3,
        authors=authors or ["author1", "author2", "author3"],
    )


def make_poems(slugs: list[str]) -> list[PoemInfo]:
    return [PoemInfo(url=f"https://stihi.ru/{s}", title=f"Title {s}") for s in slugs]


@pytest.fixture(autouse=True)
def mock_scraper(monkeypatch):
    """Replace scraper functions with controllable fakes.

    Returns a dict mapping author_slug -> list[PoemInfo].
    Populate it before calling select_next_poem to control what the fake returns.
    """
    poems_by_slug: dict[str, list[PoemInfo]] = {}

    async def fake_get_author_poems(slug: str) -> list[PoemInfo]:
        return poems_by_slug.get(
            slug,
            make_poems([f"{slug}/poem{i}" for i in range(5, 0, -1)]),
        )

    async def fake_get_poem_details(url: str) -> PoemDetails:
        return PoemDetails(url=url, title="Test Poem", author_name="Test Author")

    monkeypatch.setattr(scraper_module, "get_author_poems", fake_get_author_poems)
    monkeypatch.setattr(scraper_module, "get_poem_details", fake_get_poem_details)
    return poems_by_slug


@pytest.mark.asyncio
async def test_author_rotation():
    """Author index cycles through all authors in declared order."""
    config = make_config(["a1", "a2", "a3"])
    state = State()

    results = [await select_next_poem(config, state) for _ in range(6)]
    authors_seen = [author for _, author in results]

    assert authors_seen == ["a1", "a2", "a3", "a1", "a2", "a3"]


@pytest.mark.asyncio
async def test_prefers_new_poems(mock_scraper):
    """When a poem is absent from known_poems, it is picked first."""
    config = make_config(["author1"])
    state = State()
    state.authors["author1"] = AuthorState(
        known_poems=["https://stihi.ru/author1/3", "https://stihi.ru/author1/2"],
        published=[],
    )
    mock_scraper["author1"] = make_poems(["author1/4", "author1/3", "author1/2"])

    poem, _ = await select_next_poem(config, state)

    assert poem.url == "https://stihi.ru/author1/4"


@pytest.mark.asyncio
async def test_falls_back_to_random_unpublished(mock_scraper):
    """When no new poems exist, a random unpublished poem is chosen."""
    config = make_config(["author1"])
    state = State()
    all_urls = [f"https://stihi.ru/author1/{i}" for i in range(5, 0, -1)]
    state.authors["author1"] = AuthorState(
        known_poems=list(all_urls),
        published=all_urls[:3],
    )
    mock_scraper["author1"] = [PoemInfo(url=u, title="P") for u in all_urls]

    poem, _ = await select_next_poem(config, state)

    assert poem.url in all_urls[3:]


@pytest.mark.asyncio
async def test_history_reset(mock_scraper):
    """When all poems are published, history resets and a poem is still returned."""
    config = make_config(["author1"])
    state = State()
    all_urls = [f"https://stihi.ru/author1/{i}" for i in range(3, 0, -1)]
    state.authors["author1"] = AuthorState(
        known_poems=list(all_urls),
        published=list(all_urls),
    )
    mock_scraper["author1"] = [PoemInfo(url=u, title="P") for u in all_urls]

    poem, _ = await select_next_poem(config, state)

    assert poem.url in all_urls
    assert len(state.authors["author1"].published) == 1


@pytest.mark.asyncio
async def test_no_duplicates_until_exhausted(mock_scraper):
    """All poems are published exactly once before any repeats."""
    config = make_config(["author1"])
    state = State()
    n = 4
    all_urls = [f"https://stihi.ru/author1/{i}" for i in range(n, 0, -1)]
    mock_scraper["author1"] = [PoemInfo(url=u, title="P") for u in all_urls]

    results = [await select_next_poem(config, state) for _ in range(n)]
    seen = [poem.url for poem, _ in results]

    assert len(set(seen)) == n
