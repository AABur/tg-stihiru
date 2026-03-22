# tg-stihiru

[![CI](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml/badge.svg)](https://github.com/AABur/tg-stihiru/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/AABur/tg-stihiru/branch/main/graph/badge.svg)](https://codecov.io/gh/AABur/tg-stihiru)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![ty](https://img.shields.io/badge/type--checked-ty-blue?labelColor=orange)](https://github.com/astral-sh/ty)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/AABur/tg-stihiru/blob/main/LICENSE)
[![Renovate](https://img.shields.io/badge/renovate-enabled-brightgreen.svg?logo=renovate)](https://renovateapp.com/)

Telegram publisher bot that automatically posts poems from [stihi.ru](https://stihi.ru) on a configurable schedule.

## Features

- Scheduled posts at configurable times with timezone support
- Round-robin rotation through multiple authors
- Prefers newly published poems; falls back to random unpublished
- Resets history per author when all poems are exhausted
- Sends photo post if image is available, text post otherwise
- Persistent state across restarts (JSON file)

## Quick Start

### 1. Configure

```bash
cp config.ini.example config.ini
# Edit config.ini: add your bot token, channel, authors, and schedule
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Run

```bash
uv run python -m tg_stihiru.main
```

The bot starts and waits for the next scheduled slot. Use Ctrl+C to stop.

## Configuration

```ini
[bot]
token = YOUR_BOT_TOKEN        # from @BotFather
channel_id = @your_channel    # or numeric chat ID

[schedule]
time_zone = Europe/Moscow     # IANA timezone name
start_time = 09:00            # first post of the day
end_time = 21:00              # last post of the day
interval = 3                  # hours between posts

[authors]
authors = sabul, poeziya1, ovbur   # stihi.ru author slugs
```

With `start_time=09:00`, `end_time=21:00`, `interval=3`, posts go out at: 09:00, 12:00, 15:00, 18:00, 21:00.

## How It Works

1. At each scheduled slot, the next author is selected (round-robin).
2. The bot fetches the author's poem list from stihi.ru.
3. If a new poem has appeared since last check — it is posted.
4. Otherwise a random unpublished poem is posted.
5. When all poems have been published, history resets and the cycle restarts.
6. State is saved to `state.json` after each post.

## Development

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for package management

### Setup

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
make install
```

### Running Tests

```bash
make test

# With coverage
make test-cov

# Across all Python versions
make test-matrix
```

### Code Quality

```bash
# Run all checks (lint, format, type-check)
make verify

# Auto-fix lint and format issues
make fix
```

### Prek

```bash
prek install
prek run --all-files
```
## Dependency Updates

This project uses [Renovate](https://renovateapp.com/) to keep dependencies up to date automatically. Renovate will open pull requests when new versions of dependencies are available.

To enable it, install the [Renovate GitHub App](https://github.com/apps/renovate) and grant it access to this repository.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
