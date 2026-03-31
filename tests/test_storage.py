"""Tests for state persistence (load/save JSON)."""

from __future__ import annotations

import importlib
import json
from pathlib import Path

from tg_stihiru.storage import AuthorState, State, load_state, save_state


def test_load_state_no_file(tmp_path):
    """Missing state file returns a fresh empty State."""
    state = load_state(str(tmp_path / "nonexistent.json"))
    assert state.author_index == 0
    assert state.authors == {}


def test_save_and_load_roundtrip(tmp_path):
    """State survives a save/load cycle unchanged."""
    path = str(tmp_path / "state.json")
    state = State(
        author_index=2,
        authors={
            "sabul": AuthorState(
                known_poems=["https://stihi.ru/1", "https://stihi.ru/2"],
                published=["https://stihi.ru/1"],
            )
        },
    )

    save_state(state, path)
    loaded = load_state(path)

    assert loaded.author_index == 2
    assert "sabul" in loaded.authors
    assert loaded.authors["sabul"].known_poems == [
        "https://stihi.ru/1",
        "https://stihi.ru/2",
    ]
    assert loaded.authors["sabul"].published == ["https://stihi.ru/1"]


def test_save_state_creates_valid_json(tmp_path):
    """save_state writes valid JSON that is human-readable."""
    path = str(tmp_path / "state.json")
    save_state(State(author_index=1), path)

    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)

    assert data["author_index"] == 1
    assert data["authors"] == {}


def test_load_state_empty_file(tmp_path):
    """Empty state file (e.g. created by touch) returns a fresh State."""
    path = tmp_path / "state.json"
    path.write_text("", encoding="utf-8")

    state = load_state(str(path))
    assert state.author_index == 0
    assert state.authors == {}


def test_load_state_with_missing_fields(tmp_path):
    """JSON file with partial data loads without errors."""
    path = tmp_path / "state.json"
    path.write_text(json.dumps({"author_index": 3}), encoding="utf-8")

    state = load_state(str(path))
    assert state.author_index == 3
    assert state.authors == {}


def test_default_state_path_from_env(monkeypatch):
    """STATE_PATH env var overrides the default state file path."""
    monkeypatch.setenv("STATE_PATH", "/tmp/custom_state.json")
    import tg_stihiru.storage as storage

    importlib.reload(storage)
    assert storage.DEFAULT_STATE_PATH == "/tmp/custom_state.json"
    # Restore default after reload
    monkeypatch.delenv("STATE_PATH")
    importlib.reload(storage)
