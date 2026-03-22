# tg-stihiru

Telegram bot that sends poems from stihiru

## Installation

Install using pip:

```bash
pip install tg_stihiru
```

Or using uv (recommended):

```bash
uv add tg_stihiru
```

## Quick Start

```python
import tg_stihiru

print(tg_stihiru.__version__)
```

## Development

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) for package management

### Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/AABur/tg-stihiru.git
cd tg-stihiru
uv sync --group dev
```

### Running Tests

```bash
uv run pytest
```

### Code Quality

```bash
# Lint
uv run ruff check .

# Format
uv run ruff format .

# Type check
uv run ty check
```

### Prek Hooks

Install prek hooks:

```bash
prek install
```

## License

This project is licensed under the MIT License - see the [LICENSE](https://github.com/AABur/tg-stihiru/blob/main/LICENSE) file for details.
