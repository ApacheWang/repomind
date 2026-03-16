# Contributing to RepoMind

Thank you for your interest in contributing to RepoMind! 🎉

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/repomind.git`
3. Install in development mode: `pip install -e ".[dev]"`
4. Run tests: `pytest`

## Development

### Project Structure

```
repomind/
├── src/repomind/
│   ├── cli.py           # CLI entry point
│   ├── analyzers/       # Core analyzers
│   │   ├── languages.py # Language detection
│   │   ├── structure.py # Architecture analysis
│   │   ├── security.py  # Security scanning
│   │   ├── dependencies.py # Dependency audit
│   │   └── health.py    # Health score calculation
│   ├── formatters/      # Output formatters
│   └── plugin.py        # Plugin system
├── tests/               # Test suite
└── docs/                # Documentation
```

### Code Style

- We use [Ruff](https://docs.astral.sh/ruff/) for linting and formatting
- Run `ruff check .` to lint
- Run `ruff format .` to format
- Line length: 100 characters

### Writing Tests

- Place tests in the `tests/` directory
- Use pytest fixtures for common setup
- Aim for meaningful test coverage

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add new analyzer
fix: resolve language detection bug
docs: update README
refactor: improve health score algorithm
test: add security analyzer tests
```

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes with tests
3. Ensure all tests pass: `pytest`
4. Update documentation if needed
5. Open a Pull Request with a clear description

## Reporting Issues

Please use the [GitHub Issues](https://github.com/ApacheWang/repomind/issues) page to report bugs or request features.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
