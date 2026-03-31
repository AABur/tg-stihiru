"""Tests for configuration loading and validation."""

from __future__ import annotations

import textwrap
from datetime import time
from pathlib import Path

import pytest

from tg_stihiru.config import Config, _parse_time, load_config


def write_config(tmp_path: Path, content: str) -> str:
    config_file = tmp_path / "config.ini"
    config_file.write_text(textwrap.dedent(content), encoding="utf-8")
    return str(config_file)


VALID_CONFIG = """
    [bot]
    token = abc123
    channel_id = @test_channel

    [schedule]
    time_zone = Europe/Moscow
    start_time = 09:00
    end_time = 21:00
    interval = 3

    [authors]
    authors = sabul, poeziya1, ovbur
"""


def test_load_config_valid(tmp_path):
    """Valid config.ini produces a correct Config object."""
    path = write_config(tmp_path, VALID_CONFIG)
    config = load_config(path)

    assert isinstance(config, Config)
    assert config.token == "abc123"
    assert config.channel_id == "@test_channel"
    assert config.time_zone == "Europe/Moscow"
    assert config.start_time == time(9, 0)
    assert config.end_time == time(21, 0)
    assert config.interval_hours == 3
    assert config.authors == ["sabul", "poeziya1", "ovbur"]


def test_load_config_trims_whitespace(tmp_path):
    """Whitespace around author names is stripped."""
    content = VALID_CONFIG.replace(
        "authors = sabul, poeziya1, ovbur", "authors =  a , b , c "
    )
    path = write_config(tmp_path, content)
    config = load_config(path)
    assert config.authors == ["a", "b", "c"]


def test_load_config_file_not_found():
    """Missing config file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path/config.ini")


def test_load_config_missing_token(tmp_path):
    """Missing bot token raises ValueError."""
    content = VALID_CONFIG.replace("token = abc123", "")
    path = write_config(tmp_path, content)
    with pytest.raises(ValueError, match="token"):
        load_config(path)


def test_load_config_empty_authors(tmp_path):
    """Empty authors list raises ValueError."""
    content = VALID_CONFIG.replace("authors = sabul, poeziya1, ovbur", "authors = ")
    path = write_config(tmp_path, content)
    with pytest.raises(ValueError, match="authors"):
        load_config(path)


def test_parse_time_valid():
    assert _parse_time("09:00") == time(9, 0)
    assert _parse_time("21:30") == time(21, 30)


def test_parse_time_invalid():
    with pytest.raises(ValueError, match="Invalid time"):
        _parse_time("9")
    with pytest.raises(ValueError, match="Invalid time"):
        _parse_time("not-a-time")


ENV_VARS = {
    "BOT_TOKEN": "test-token",
    "BOT_CHANNEL_ID": "@test_channel",
    "SCHEDULE_TIMEZONE": "UTC",
    "SCHEDULE_START": "09:00",
    "SCHEDULE_END": "21:00",
    "SCHEDULE_INTERVAL": "3",
    "AUTHORS": "sabul, ovbur",
}


def test_load_config_from_env(monkeypatch):
    """All required env vars produce a correct Config object."""
    for k, v in ENV_VARS.items():
        monkeypatch.setenv(k, v)
    config = load_config()
    assert config.token == "test-token"
    assert config.channel_id == "@test_channel"
    assert config.time_zone == "UTC"
    assert config.start_time == time(9, 0)
    assert config.end_time == time(21, 0)
    assert config.interval_hours == 3
    assert config.authors == ["sabul", "ovbur"]
    assert config.admin_id is None


def test_load_config_env_with_admin_id(monkeypatch):
    """BOT_ADMIN_ID is parsed as int when present."""
    for k, v in ENV_VARS.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("BOT_ADMIN_ID", "42")
    config = load_config()
    assert config.admin_id == 42


def test_load_config_env_missing_required(monkeypatch):
    """Missing required env var raises ValueError with var name."""
    for k, v in ENV_VARS.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("BOT_CHANNEL_ID")
    with pytest.raises(ValueError, match="BOT_CHANNEL_ID"):
        load_config()


def test_load_config_env_takes_priority_over_file(monkeypatch, tmp_path):
    """Env vars are used even when config.ini exists."""
    path = write_config(tmp_path, VALID_CONFIG)
    for k, v in ENV_VARS.items():
        monkeypatch.setenv(k, v)
    config = load_config(path)
    assert config.token == "test-token"  # from env, not "abc123" from file
