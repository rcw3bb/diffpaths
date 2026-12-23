# diffpaths

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) [![Version](https://img.shields.io/badge/Version-1.0.0-green.svg)](CHANGELOG.md) [![Python](https://img.shields.io/badge/Python-3.14%2B-blue)](https://www.python.org/) [![PyPI](https://img.shields.io/badge/PyPI-diffpaths-orange)](https://pypi.org/project/diffpaths/)

Extracts the added, modified, and deleted file paths from a Git diff file.

## Requirements

- Python 3.14+
- [Poetry](https://python-poetry.org/) 2.2+

## Setup

```powershell
poetry install
```

## Configuration

The configuration directory is bootstrapped by `env-dir-bootstrap`, which copies `logging.ini` into it. Set the
`DIFFPATHS_CONFIG_DIR` environment variable to override the default location. Logs are written to `diffpaths.log`.

## Development

Run the tests with coverage (minimum 80%):

```powershell
poetry run pytest --cov=diffpaths tests --cov-report html
```

Format and lint (the linter must score 10/10):

```powershell
poetry run black diffpaths; poetry run pylint diffpaths
```

## License

This project is licensed under the [MIT License](LICENSE).
