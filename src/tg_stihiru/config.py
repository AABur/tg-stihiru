"""Configuration loader for tg-stihiru."""

from __future__ import annotations

import configparser
import os
from dataclasses import dataclass
from datetime import time
from pathlib import Path


@dataclass
class Config:
    """Bot configuration."""

    token: str
    channel_id: str
    time_zone: str
    start_time: time
    end_time: time
    interval_hours: int
    authors: list[str]
    admin_id: int | None = None


def _parse_time(value: str) -> time:
    """Parse HH:MM string into a time object."""
    parts = value.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time format: {value!r}, expected HH:MM")
    return time(int(parts[0]), int(parts[1]))


def _load_from_env() -> Config:
    """Load configuration from environment variables.

    Returns:
        Populated Config dataclass.

    Raises:
        ValueError: If a required environment variable is missing or malformed.
    """

    def require(name: str) -> str:
        val = os.environ.get(name, "").strip()
        if not val:
            raise ValueError(f"Required env var {name} is not set")
        return val

    admin_raw = os.environ.get("BOT_ADMIN_ID", "").strip()
    authors_raw = require("AUTHORS")
    authors = [a.strip() for a in authors_raw.split(",") if a.strip()]
    if not authors:
        raise ValueError("AUTHORS env var is empty")

    return Config(
        token=require("BOT_TOKEN"),
        channel_id=require("BOT_CHANNEL_ID"),
        admin_id=int(admin_raw) if admin_raw else None,
        time_zone=require("SCHEDULE_TIMEZONE"),
        start_time=_parse_time(require("SCHEDULE_START")),
        end_time=_parse_time(require("SCHEDULE_END")),
        interval_hours=int(require("SCHEDULE_INTERVAL")),
        authors=authors,
    )


def load_config(path: str = "config.ini") -> Config:
    """Load and validate configuration.

    If the ``BOT_TOKEN`` environment variable is set, all configuration is
    read from environment variables (cloud/production mode). Otherwise the
    config is loaded from *path* (local development mode).

    Args:
        path: Path to the config file (used only when env vars are absent).

    Returns:
        Populated Config dataclass.

    Raises:
        FileNotFoundError: If the config file does not exist (file mode only).
        ValueError: If a required field is missing or malformed.
    """
    if os.environ.get("BOT_TOKEN"):
        return _load_from_env()

    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    parser = configparser.ConfigParser()
    parser.read(config_path, encoding="utf-8")

    def require(section: str, key: str) -> str:
        value = parser.get(section, key, fallback=None)
        if not value:
            raise ValueError(f"Missing required config: [{section}] {key}")
        return value.strip()

    authors_raw = require("authors", "authors")
    authors = [a.strip() for a in authors_raw.split(",") if a.strip()]
    if not authors:
        raise ValueError("authors list is empty")

    admin_id_raw = parser.get("bot", "admin_id", fallback="").strip()
    admin_id = int(admin_id_raw) if admin_id_raw else None

    return Config(
        token=require("bot", "token"),
        channel_id=require("bot", "channel_id"),
        time_zone=require("schedule", "time_zone"),
        start_time=_parse_time(require("schedule", "start_time")),
        end_time=_parse_time(require("schedule", "end_time")),
        interval_hours=int(require("schedule", "interval")),
        authors=authors,
        admin_id=admin_id,
    )
