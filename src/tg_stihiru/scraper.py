"""stihi.ru HTML scraper."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://stihi.ru"
ENCODING = "windows-1251"
TIMEOUT = 30.0


@dataclass
class PoemInfo:
    """Basic poem info extracted from an author page listing."""

    url: str
    title: str


@dataclass
class PoemDetails:
    """Full poem details extracted from a poem page."""

    url: str
    title: str
    author_name: str
    image_url: str | None = field(default=None)


def _decode(content: bytes) -> str:
    """Decode bytes from windows-1251 to str."""
    return content.decode(ENCODING, errors="replace")


def _make_soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


async def get_author_poems(author_slug: str) -> list[PoemInfo]:
    """Fetch the poem list for an author (first page only).

    Args:
        author_slug: Author slug as it appears in stihi.ru URLs.

    Returns:
        List of PoemInfo, newest poems first (as ordered by the site).
    """
    url = f"{BASE_URL}/avtor/{author_slug}"
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()
        html = _decode(response.content)

    soup = _make_soup(html)
    poems: list[PoemInfo] = []
    for link in soup.find_all("a", class_="poemlink"):
        href = str(link.get("href") or "")
        title = link.get_text(strip=True)
        if href and title:
            full_url = BASE_URL + href if href.startswith("/") else href
            poems.append(PoemInfo(url=full_url, title=title))

    logger.debug("Found %d poems for author %s", len(poems), author_slug)
    return poems


async def get_poem_details(poem_url: str) -> PoemDetails:
    """Fetch full details for a single poem.

    Args:
        poem_url: Full URL of the poem page.

    Returns:
        PoemDetails with title, author name, and optional image URL.
    """
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        response = await client.get(poem_url)
        response.raise_for_status()
        html = _decode(response.content)

    soup = _make_soup(html)

    h1 = soup.find("h1")
    title = h1.get_text(strip=True) if h1 else "Без названия"

    author_tag = soup.select_one(".titleauthor a")
    author_name = author_tag.get_text(strip=True) if author_tag else "Неизвестный автор"

    # Check og:image; skip the generic site logo
    image_url: str | None = None
    og_image = soup.find("meta", property="og:image")
    if og_image:
        content = str(og_image.get("content") or "")
        if content and "logo" not in content:
            image_url = content

    return PoemDetails(
        url=poem_url,
        title=title,
        author_name=author_name,
        image_url=image_url,
    )
