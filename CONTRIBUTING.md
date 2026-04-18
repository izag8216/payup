# Contributing to payup

Thank you for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/izag8216/payup.git
cd payup
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest                    # Run all tests
pytest --cov=payup        # Run with coverage report
ruff check src/           # Lint
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/my-feature`)
3. Make your changes
4. Ensure all tests pass (`pytest`)
5. Ensure linting passes (`ruff check src/`)
6. Commit with conventional commits (`feat:`, `fix:`, `docs:`, etc.)
7. Open a Pull Request

## Code Style

- Python 3.10+
- Type annotations on all function signatures
- Follow PEP 8
- Line length: 100 characters max
- Use `ruff` for formatting and linting

## Reporting Issues

- Use the GitHub issue tracker
- Include Python version, OS, and steps to reproduce
- For bugs, include the full error output
