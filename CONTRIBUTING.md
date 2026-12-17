# Contributing

## Quick Reference

Run `make help` to see all available commands with descriptions.

## Development Setup

**Prerequisites:**

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for package management
- [pre-commit](https://pre-commit.com) for git hooks (`uv tool install pre-commit`)

**Install:**

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
make install
pre-commit install
```

Copy and fill in the config:

```bash
cp config.ini.example config.ini
# Edit config.ini: add your bot token, channel, authors, and schedule
```

## Project Architecture

```
src/tg_stihiru/
├── config.py     — loads and validates config.ini; returns Config dataclass
├── scraper.py    — async HTTP client for stihi.ru; decodes windows-1251
├── storage.py    — reads/writes state.json (author index, poem history)
├── selector.py   — round-robin author selection and poem picking logic
├── publisher.py  — formats posts and sends via Telegram Bot API
├── scheduler.py  — builds APScheduler cron slots from config
└── main.py       — entrypoint: wires everything together

tests/            — mirrors src/ structure exactly
```

Data flows in one direction: `config → scheduler → selector → scraper → publisher → storage`.

## Testing

```bash
make test          # run tests
make test-cov      # run tests with coverage report
make test-matrix   # run tests across all Python versions (requires hatch)
```

**Conventions:**

- Test location mirrors source: `src/tg_stihiru/foo.py` → `tests/test_foo.py`
- **80% coverage threshold is enforced** — the test suite fails below it
- pytest only — no `unittest`, no `TestCase` subclasses
- Use plain `assert` and `pytest.raises`; never `assertEqual` or `assertRaises`
- Use `monkeypatch` and `pytest-mock` for mocking; avoid patching internals you don't own

## Code Quality

```bash
make verify        # run all checks (lint + format check + type check)
make fix           # auto-fix lint and format issues
make lint          # ruff linter only
make format        # ruff formatter only
make type-check    # ty static type checker only
make pysentry      # scan dependencies for vulnerabilities
```

**What each check does:**

| Tool | What it catches |
|------|----------------|
| `ruff check` | style issues, unused imports, common bugs |
| `ruff format` | code formatting (line length, whitespace, quotes) |
| `ty check` | static type errors (Astral ty) |

`make verify` runs all three without modifying files — use it before pushing.
`make fix` auto-fixes lint and format issues but cannot fix type errors.

## Docker

For local testing with Docker:

```bash
make docker-build   # build the image
make docker-run     # start the container (mounts config.ini and state.json)
make docker-logs    # tail container logs
make docker-stop    # stop and remove the container
```

The container mounts `config.ini` (read-only) and `state.json` from the current directory.

## Commit Guidelines

Use [Conventional Commits](https://www.conventionalcommits.org/):

| Type | When to use |
|------|-------------|
| `feat:` | New functionality |
| `fix:` | Bug fix |
| `docs:` | Documentation only |
| `test:` | Tests only |
| `refactor:` | No behavior change |
| `config:` | Configuration |
| `chore:` | Maintenance |

Rules:
- Present tense, imperative mood: `add feature` not `added feature`
- First line under 50 characters
- Focus on *what* and *why*, not *how*

## Pull Request Process

1. Create a feature branch: `git checkout -b feat/<name>`
2. Run `make verify` and `make test` before pushing
3. Open a PR: `gh pr create` — no direct push to `main`
4. CI must pass before merging

## stihi.ru Scraping Reference

> `stihi.ru` has no public JSON API. It exposes server-rendered HTML with `windows-1251` encoding.
> Always decode responses: `iconv -f windows-1251 -t utf-8`

### Public Read Endpoints

Only the endpoints used by this bot:

**1. Author page**

- Pattern: `/avtor/{author_slug}`
- Example: `https://stihi.ru/avtor/agnija2`
- Returns: author name, bio, list of poem links
- Poem links: `<li><a href="/YYYY/MM/DD/ID" class="poemlink">`

**2. Author pagination**

- Pattern: `/avtor/{author_slug}&s={offset}`
- Example: `https://stihi.ru/avtor/agnija2&s=50`
- Note: legacy URL shape — not `?start=N`; increments by 50

**3. Poem page**

- Pattern: `/{YYYY}/{MM}/{DD}/{id}`
- Example: `https://stihi.ru/2026/03/17/12`
- Returns: poem title, full text, author link
- Parse: `<h1>` for title, `.text` for poem body

### Recommended Scraping Strategy

**Minimal content graph:**

1. Discover authors via known slugs or `/search.html`.
2. Fetch `/avtor/{slug}`.
3. Extract poem links `/{YYYY}/{MM}/{DD}/{id}`.
4. Fetch poem pages.

**Parsing rules:**

- Always decode `windows-1251`
- Parse HTML, not network XHR
- Expect old-school markup and inconsistent CSS classes between templates
- Preserve relative links exactly as emitted by the site
- Do not normalize legacy query shapes like `/avtor/slug&s=50`

**Practical cautions:**

- Do not assume stable DOM class names across all templates
- Title, body, and links are more reliable than CSS classes

### Ready-To-Use Curl Examples

```bash
# Author page
curl -s 'https://stihi.ru/avtor/agnija2' | iconv -f windows-1251 -t utf-8

# Poem page
curl -s 'https://stihi.ru/2026/03/17/12' | iconv -f windows-1251 -t utf-8
```
