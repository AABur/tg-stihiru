# tg-stihiru Design Spec

**Date:** 2026-03-29
**Status:** Implemented

## Problem

Publish poems from stihi.ru to a Telegram channel on a regular schedule without manual effort.
stihi.ru has no JSON API — all data comes from HTML scraping with windows-1251 encoding.

## Goals

- Automated scheduled posting (configurable times, timezone-aware)
- Round-robin rotation across multiple authors
- Prefer newly published poems; fall back to random unpublished
- Never repeat a poem until all are exhausted, then restart
- Photo post if image available, text post otherwise
- Persistent state across restarts
- Admin command (`/post`) for manual testing

## Non-Goals

- Web UI or dashboard
- Multi-channel support
- Comment moderation or interaction

---

## Architecture

```
config.ini
    │
    ▼
config.py ──────────────────────────────────────────────┐
                                                        │
main.py (entrypoint)                                    │
  ├── Application (python-telegram-bot)                 │
  │     └── /post command handler                       │
  ├── AsyncIOScheduler (APScheduler)                    │
  │     └── publish_job() at each cron slot             │
  └── publish_job()                                     │
        ├── selector.py ◄── scraper.py (stihi.ru HTML) ◄┘
        │         └── storage.py (state.json)
        └── publisher.py (Telegram send_photo / send_message)
```

## Modules

### `config.py`
Reads `config.ini` via `configparser`. Validates required fields. Parses `start_time`/`end_time` as `datetime.time`. Returns a `Config` dataclass.

Optional field: `admin_id` (int) — restricts `/post` command to one user.

### `scraper.py`
Async HTTP client over `httpx`. All responses decoded from `windows-1251`.

- `get_author_poems(slug)` — fetches `/avtor/{slug}`, parses `<a class="poemlink">` links. Returns `list[PoemInfo]` newest-first.
- `get_poem_details(url)` — fetches poem page, extracts `<h1>` title, `.titleauthor a` author, `og:image` meta for image URL.

### `storage.py`
JSON file (`state.json`) with:
```json
{
  "author_index": 1,
  "authors": {
    "slug": {
      "known_poems": ["url", ...],
      "published": ["url", ...]
    }
  }
}
```
`load_state()` returns fresh `State` if file absent. `save_state()` writes in-place (not atomic).

### `selector.py`
Core selection logic per publish slot:

1. Get current author from `config.authors[state.author_index]`
   - If index out of range (config changed), reset to 0.
2. Fetch current poem list from scraper.
3. Compute `new_urls` = poems not in `known_poems`.
4. Replace `known_poems` with current list (full replacement, first page only). Side effect: URLs that scroll off the first page disappear from `known_poems` on the next fetch.
5. Compute `unpublished` = poems not in `published`.
6. If `unpublished` is empty → reset `published`, use all poems.
7. If newest new URL is unpublished → pick it. Else → pick random from `unpublished`.
8. Append chosen URL to `published`. Advance `author_index` (mod len).
9. Fetch and return `(PoemDetails, author_slug)` tuple for chosen URL.

### `publisher.py`
- Formats caption: `*Title*\nAuthor\nhttps://stihi.ru/...` (Markdown v1 / `ParseMode.MARKDOWN`). Special characters `*`, `_`, `` ` `` are escaped in title and author before insertion.
- If `image_url` is set → `send_photo`. Else → `send_message`.

### `scheduler.py`
- `compute_slots(start, end, interval_hours)` → `list[tuple[int, int]]`
  - e.g. 09:00–21:00 / 3h → `[(9,0),(12,0),(15,0),(18,0),(21,0)]`
- `setup_scheduler(job_fn, config)` → `AsyncIOScheduler`
  - Passes explicit event loop to `AsyncIOScheduler` via `get_running_loop()` (falls back to `get_event_loop()` if no loop is running) to avoid conflicts with python-telegram-bot's loop.
  - Each slot gets a `CronTrigger` with `misfire_grace_time=300s`.

### `main.py`
Entrypoint:
1. Load config + state.
2. Build `Application` (python-telegram-bot).
3. Register `/post` command handler (admin check if `admin_id` set).
4. `async with app: app.start() → updater.start_polling() → scheduler.start()`.
5. Wait for SIGINT/SIGTERM via `asyncio.Event` + signal handlers, then shut down in order: `scheduler.shutdown() → updater.stop() → app.stop()`.

---

## Configuration

```ini
[bot]
token = ...
channel_id = @channel_or_-100id
admin_id = 123456789        ; optional

[schedule]
time_zone = Europe/Moscow   ; IANA timezone
start_time = 09:00
end_time   = 21:00
interval   = 3              ; hours

[authors]
authors = slug1, slug2, slug3
```

---

## Tech Stack

| Concern | Library |
|---------|---------|
| Telegram API | `python-telegram-bot` ~21 |
| HTTP scraping | `httpx` (async) |
| HTML parsing | `beautifulsoup4` |
| Scheduling | `apscheduler` ~3.10 |
| Timezone | `pytz` |
| State | JSON file (stdlib) |
| Config | `configparser` (stdlib) |

---

## Key Design Decisions

**HTML scraping over API** — stihi.ru has no public JSON API; all endpoints return server-rendered HTML in windows-1251. Scraper decodes content explicitly.

**JSON file for state** — no database needed for a single-instance bot. Simple, inspectable, version-control friendly. State is written in-place (not atomic); a crash mid-write could corrupt `state.json`, but this is an acceptable trade-off given the bot's single-instance, low-frequency write pattern.

**`AsyncIOScheduler` with explicit event loop** — APScheduler must share the same event loop as python-telegram-bot. The loop is captured via `get_running_loop()` (falls back to `get_event_loop()`) and passed explicitly to `AsyncIOScheduler` to avoid scheduler jobs running on a different loop.

**Round-robin at slot level** — one author per slot, not one author per day. Keeps the feed varied even with many authors and infrequent slots.

**`known_poems` vs `published`** — two separate lists let the bot distinguish between "we've seen this poem before" (known) and "we've already posted it" (published). This enables the "prefer new" logic without fetching the same page twice.

---

## Testing

32 unit tests, 96% coverage. All tests are pure pytest (no unittest). Tests that touch scraper/publisher use `monkeypatch` or `unittest.mock` — no real HTTP calls.

```bash
uv run pytest           # run tests
uv run ruff check .     # lint
```
