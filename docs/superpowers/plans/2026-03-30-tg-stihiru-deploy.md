# tg-stihiru Deploy & Verify Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Verify the completed bot implementation passes all quality gates and is ready to run in production via Docker.

**Architecture:** Bot is already fully implemented (32 tests, 96% coverage). This plan covers final verification, Docker build, and production run checklist.

**Tech Stack:** Python 3.12, uv, pytest, ruff, Docker (multi-stage), python-telegram-bot 21, APScheduler 3.10

---

> **Note:** Core implementation is complete. This plan covers only verification and deployment tasks.

---

### Task 1: Full Quality Check

**Files:**
- Read: `pyproject.toml`

- [ ] **Step 1: Install all dependencies**

```bash
uv sync --dev
```

Expected: all packages resolved, no errors.

- [ ] **Step 2: Run linter**

```bash
uv run ruff check .
```

Expected: no errors.

- [ ] **Step 3: Run tests with coverage**

```bash
uv run pytest
```

Expected: all 32 tests pass, coverage ≥ 96%.

- [ ] **Step 4: Run type checker**

```bash
uv run ty check src/
```

Expected: no errors.

---

### Task 2: Docker Build

**Files:**
- Read: `Dockerfile`

- [ ] **Step 1: Build the image**

```bash
docker build -t tg-stihiru .
```

Expected: build completes without errors, two stages (builder + runtime).

- [ ] **Step 2: Verify image runs**

```bash
docker run --rm tg-stihiru python -c "import tg_stihiru; print('ok')"
```

Expected: prints `ok`.

---

### Task 3: Production Config

**Files:**
- Read: `config.ini.example`
- Create: `config.ini` (from example, not committed)

- [ ] **Step 1: Copy example config**

```bash
cp config.ini.example config.ini
```

- [ ] **Step 2: Fill in real values**

Edit `config.ini`:
- `token` — bot token from @BotFather
- `channel_id` — channel username (e.g. `@mychannel`) or numeric ID (e.g. `-1001234567890`)
- `admin_id` — your Telegram user ID (get from @userinfobot)
- `time_zone` — IANA timezone (e.g. `Europe/Moscow`)
- `authors` — comma-separated stihi.ru slugs

- [ ] **Step 3: Verify config.ini is gitignored**

```bash
git status config.ini
```

Expected: output is empty (file is gitignored, not tracked).

---

### Task 4: Production Run via Docker

- [ ] **Step 1: Create state file if it doesn't exist**

```bash
touch state.json && chmod 666 state.json
```

Docker mounts a missing path as a directory. `touch` ensures the file exists. `chmod 666` allows the container's `appuser` (uid 1000) to write to it regardless of the host uid.

- [ ] **Step 2: Run with mounted config and state volume**

```bash
docker run -d \
  --name tg-stihiru \
  --restart unless-stopped \
  -v $(pwd)/config.ini:/app/config.ini:ro \
  -v $(pwd)/state.json:/app/state.json \
  tg-stihiru
```

- [ ] **Step 3: Verify bot is running**

```bash
docker logs tg-stihiru
```

Expected: log lines like:
```
Bot started. Waiting for scheduled slots...
Scheduling N daily slots in Europe/Moscow: 09:00, 12:00, ...
```

- [ ] **Step 4: Test /post command**

In Telegram, send `/post` to the bot. Expected: bot replies "Posting now..." then posts a poem to the channel and replies "Done."

- [ ] **Step 5: Verify state.json is updated**

```bash
cat state.json
```

Expected: JSON with `author_index`, `authors` map, `published` list containing at least one URL.
