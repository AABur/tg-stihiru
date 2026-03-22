# tg-stihiru

## Language
English everywhere: code, comments, docstrings, commit messages, docs. No exceptions.

## Project Structure
```
src/
  tg_stihiru/     # application code
tests/            # mirrors src structure exactly
docs/             # documentation
```

## Testing
- pytest ONLY — no unittest, no TestCase subclasses
- Test location mirrors source location:
    src/tg_stihiru/auth/login.py → tests/auth/test_login.py
- Run tests: `uv run pytest`
- Coverage threshold: 80% (enforced — tests fail below this)
- Never use: assertEqual, assertTrue, assertRaises — use plain assert and pytest.raises

## Code Style
- Docstrings: Google style (required for all public functions/classes/modules)
- Type hints: required for all public function signatures
- Comments: minimal — only where the logic is genuinely non-obvious
- Formatter/linter: ruff (run: `uv run ruff check .` and `uv run ruff format .`)

## Docker
- Dockerfile included for containerization
- Build: `docker build -t tg-stihiru .`

## Git Workflow
1. Create feature branch: `git checkout -b feat/<name>`
2. Commit in small, logical chunks using conventional commits:
   - `feat:` new functionality
   - `fix:` bug fix
   - `docs:` documentation only
   - `test:` tests only
   - `refactor:` no behavior change
   - `config:` configuration
   - `chore:` maintenance
3. Before merging: `gh pr create` (no direct push to main)
4. Security review before publishing: `uv run semgrep --config=auto .`

## Commands
```bash
uv sync --dev          # install all dependencies
uv run pytest          # run tests
uv run ruff check .    # lint
uv run ruff format .   # format
uv run semgrep --config=auto .  # security scan
gh run list            # check CI status
```

## Verification Workflow
After implementing changes: run `uv run pytest` and show output before committing.
Do not mark a task complete without verifying tests pass.
