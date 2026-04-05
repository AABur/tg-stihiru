# Contributing

## Development Setup

**Prerequisites:**

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for package management
- [prek](https://github.com/abravalheri/prek) for pre-commit hooks (`pip install prek`)

**Install:**

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
make install
prek install
```

## Running Tests

```bash
make test

# With coverage report
make test-cov

# Across all Python versions
make test-matrix
```

## Code Quality

```bash
# Run all checks (lint, format, type-check)
make verify

# Auto-fix lint and format issues
make fix
```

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

- Present tense, imperative mood: `add feature` not `added feature`
- First line under 50 characters

## Pull Request Process

1. Create a feature branch: `git checkout -b feat/<name>`
2. Run `make verify` before pushing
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
- Anonymous readers appear as plain text, not links

### Ready-To-Use Curl Examples

```bash
# Author page
curl -s 'https://stihi.ru/avtor/agnija2' | iconv -f windows-1251 -t utf-8

# Poem page
curl -s 'https://stihi.ru/2026/03/17/12' | iconv -f windows-1251 -t utf-8
```
