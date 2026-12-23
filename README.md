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

## Usage

```python
from diffpaths import extract_changed_paths

result = extract_changed_paths("changes.diff", base_dir="/repo")
# {"added": ["/repo/a.txt"], "modified": ["/repo/src/b.txt"], "deleted": ["/repo/c.txt"]}
```

`extract_changed_paths(diff_file_path, base_dir=None)` reads a Git diff file (relative or absolute path) and returns a
dictionary with `added`, `modified`, and `deleted` keys, each mapped to a list of paths in first-seen order without
duplicates. Paths keep the spelling used in the diff without the `a/`, `b/`, and `/dev/null` markers. A rename is
reported as the old path deleted and the new path added. When `base_dir` is supplied, every path is prefixed with it
using exactly one `/` separator.

An omitted `diff_file_path` raises `TypeError`, a nonexistent path raises `FileNotFoundError`, a directory raises
`IsADirectoryError`, and any other non-regular path raises `ValueError`. Invalid UTF-8 bytes outside file-path headers
are tolerated.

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
