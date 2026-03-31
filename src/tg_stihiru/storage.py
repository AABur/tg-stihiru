"""Persistent JSON state storage for published poems."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_STATE_PATH = os.environ.get("STATE_PATH", "state.json")


@dataclass
class AuthorState:
    """Per-author tracking state."""

    known_poems: list[str] = field(default_factory=list)
    published: list[str] = field(default_factory=list)


@dataclass
class State:
    """Global bot state persisted across restarts."""

    author_index: int = 0
    authors: dict[str, AuthorState] = field(default_factory=dict)


def load_state(path: str = DEFAULT_STATE_PATH) -> State:
    """Load state from a JSON file.

    Args:
        path: Path to the state file.

    Returns:
        Loaded State, or a fresh empty State if the file does not exist.
    """
    state_path = Path(path)
    if not state_path.exists():
        logger.info("State file not found, starting fresh: %s", path)
        return State()

    with state_path.open(encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        logger.info("State file is empty, starting fresh: %s", path)
        return State()
    data = json.loads(content)

    authors = {
        slug: AuthorState(
            known_poems=entry.get("known_poems", []),
            published=entry.get("published", []),
        )
        for slug, entry in data.get("authors", {}).items()
    }
    return State(
        author_index=data.get("author_index", 0),
        authors=authors,
    )


def save_state(state: State, path: str = DEFAULT_STATE_PATH) -> None:
    """Save state to a JSON file.

    Args:
        state: Current bot state.
        path: Path to the state file.
    """
    data = {
        "author_index": state.author_index,
        "authors": {
            slug: {
                "known_poems": author.known_poems,
                "published": author.published,
            }
            for slug, author in state.authors.items()
        },
    }
    with Path(path).open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.debug("State saved to %s", path)
