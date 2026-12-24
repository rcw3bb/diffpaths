# diffpaths

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) [![Version](https://img.shields.io/badge/Version-1.0.0-green.svg)](CHANGELOG.md) [![Python](https://img.shields.io/badge/Python-3.14%2B-blue)](https://www.python.org/) [![PyPI](https://img.shields.io/badge/PyPI-diffpaths-orange)](https://pypi.org/project/diffpaths/)

Extracts the added, modified, and deleted file paths from a Git diff file.

## Requirements

- Python 3.14+

## Installation

Add the library to your project with any of the following tools:

```powershell
# pip
pip install diffpaths

# Poetry
poetry add diffpaths

# uv
uv add diffpaths
```

## Configuration

The configuration directory is bootstrapped by `env-dir-bootstrap`, which copies `logging.ini` into it. Set the
`DIFFPATHS_CONFIG_DIR` environment variable to override the default location. Logs are written to `diffpaths.log`.

## Usage

```python
from diffpaths import ChangeType, extract_changed_paths

result = extract_changed_paths("changes.diff", base_dir="/repo")
# On Linux/macOS:
# {ChangeType.ADDED: ["/repo/a.txt"], ChangeType.MODIFIED: ["/repo/src/b.txt"], ChangeType.DELETED: ["/repo/c.txt"]}
added = result[ChangeType.ADDED]
```

`extract_changed_paths(diff_file_path, base_dir=None)` reads a Git diff file (relative or absolute path) and returns a
dictionary keyed by the `ChangeType` members `ADDED`, `MODIFIED`, and `DELETED`, each mapped to a list of paths in
first-seen order without duplicates. The members equal their texts, so `result["added"]` works too. Paths keep the
spelling used in the diff without the `a/`, `b/`, and `/dev/null` markers, and use the directory/file separator of the
operating system (backslashes on Windows). A rename is reported as the old path deleted and the new path added.
`base_dir` may be written with forward slashes, backslashes, or a mix on any operating system; it is normalized to the
operating system's separator and every path is prefixed with it using exactly one separator.

An omitted `diff_file_path` raises `TypeError`, a nonexistent path raises `FileNotFoundError`, a directory raises
`IsADirectoryError`, and any other non-regular path raises `ValueError`. Invalid UTF-8 bytes outside file-path headers
are tolerated.

Processing is logged through `logenrich` under the `diffpaths.paths` logger: the diff file, base directory, each
collected path with its change type, and the totals are written at `DEBUG` level, and invalid diff file paths are
logged at `ERROR` level before the error is raised. Lower the root level in the bootstrapped `logging.ini` to `DEBUG` to
see the debug messages.

## Development

Requires [Poetry](https://python-poetry.org/) 2.5.3.

Install the dependencies:

```powershell
poetry install
```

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
