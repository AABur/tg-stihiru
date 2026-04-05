# tg-stihiru

[🇷🇺 Читать на русском](README.ru.md)

[![CI](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml/badge.svg)](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/AABur/tg-stihiru/branch/main/graph/badge.svg)](https://codecov.io/gh/AABur/tg-stihiru)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ty](https://img.shields.io/badge/type--checked-ty-blue?labelColor=orange)](https://github.com/astral-sh/ty)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/AABur/tg-stihiru/blob/main/LICENSE)
[![Renovate](https://img.shields.io/badge/renovate-enabled-brightgreen.svg?logo=renovate)](https://renovateapp.com/)

A Telegram bot that automatically posts poems from [stihi.ru](https://stihi.ru) to your channel on a configurable schedule. Set up a list of authors, define posting times, and the bot handles the rest — picking new poems first, rotating through authors, and keeping track of what has already been posted.

## Features

- **Scheduled posting** — posts at fixed times of day with timezone support
- **Author rotation** — cycles through multiple authors in round-robin order
- **Smart poem selection** — prefers newly published poems; falls back to random unpublished ones
- **No repeats** — tracks published poems per author; resets history when all are exhausted
- **Photo + text** — sends a photo post if an image is available, plain text otherwise
- **Persistent state** — survives restarts; resumes exactly where it left off
- **Admin command** — `/post` triggers an immediate post (optional, controlled by `admin_id`)

## Prerequisites

Before you start, make sure you have:

- **Python 3.12+** — [download](https://www.python.org/downloads/)
- **uv** — fast Python package manager: `pip install uv` or see [docs](https://docs.astral.sh/uv/)
- **A Telegram bot token** — create a bot with [@BotFather](https://t.me/BotFather) and copy the token
- **A Telegram channel** — create a channel and add your bot as an **admin** with permission to post messages
- **Author slugs from stihi.ru** — the part of the URL after `/avtor/`, e.g. `agnija2` from `stihi.ru/avtor/agnija2`

## Installation

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
uv sync
```

## Configuration

Copy the example config and fill in your values:

```bash
cp config.ini.example config.ini
```

Edit `config.ini`:

```ini
[bot]
token = YOUR_BOT_TOKEN        # from @BotFather
channel_id = @your_channel    # channel username or numeric chat ID (e.g. -1001234567890)
admin_id =                    # your Telegram user ID (from @userinfobot); leave empty to allow anyone to use /post

[schedule]
time_zone = Europe/Moscow     # IANA timezone name (e.g. UTC, America/New_York)
start_time = 09:00            # first post of the day (HH:MM, 24h)
end_time = 21:00              # last post of the day (HH:MM, 24h)
interval = 3                  # hours between posts

[authors]
authors = sabul, poeziya1, ovbur   # comma-separated stihi.ru author slugs
```

**Example schedule:** `start_time=09:00`, `end_time=21:00`, `interval=3` → posts at 09:00, 12:00, 15:00, 18:00, 21:00.

## Running

```bash
uv run python -m tg_stihiru.main
```

The bot starts, waits for the next scheduled slot, and posts automatically. Use `Ctrl+C` to stop.

## Running with Docker

```bash
docker build -t tg-stihiru .
touch state.json && chmod 666 state.json
docker run -d \
  --name tg-stihiru \
  --restart unless-stopped \
  -v $(pwd)/config.ini:/app/config.ini:ro \
  -v $(pwd)/state.json:/app/state.json \
  tg-stihiru
```

## How It Works

1. At each scheduled slot, the next author is selected (round-robin).
2. The bot fetches the author's poem list from stihi.ru.
3. If a new poem has appeared since the last check — it is posted.
4. Otherwise, a random unpublished poem is selected.
5. When all poems for an author have been posted, history resets and the cycle restarts.
6. State is saved to `state.json` after each post.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, testing, and contribution guidelines.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
