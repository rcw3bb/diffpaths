# diffpaths

## Purpose

diffpaths (v1.0.0) extracts the added, modified, and deleted file paths from a Git diff file. It is a Python `>=3.14` package managed with Poetry (PEP 621 config in `pyproject.toml`). Logging uses `logenrich`; the config directory is bootstrapped by `env-dir-bootstrap`. Author: Ron Webb. Dev tools: Black, Pylint, Pytest, Pytest-Cov.

- Install: `poetry install`
- Test with coverage (minimum 80%): `poetry run pytest --cov=diffpaths tests --cov-report html`
- Format and lint (Pylint must score 10/10): `poetry run black diffpaths; poetry run pylint diffpaths`

## Tree

- diffpaths/ — main package; all new modules go here
- diffpaths/__init__.py — defines `__app_name__`, `__version__`, bootstraps config (before importing the modules), exposes `CONF_DIR`, `ChangeType` and `extract_changed_paths`
- diffpaths/change_type.py — `ChangeType` string enumeration (`ADDED`, `MODIFIED`, `DELETED`)
- diffpaths/paths.py — `extract_changed_paths`: parses a Git diff file into `ChangeType`-keyed path lists using the OS separator, with debug logging
- diffpaths/logging.ini — logging config bootstrapped into `DIFFPATHS_CONFIG_DIR`; logs to `diffpaths.log`
- tests/ — tests mirroring the `diffpaths/` structure (`test_*.py`); `test_init.py`, `test_paths.py`, `test_change_type.py`
- pyproject.toml — Poetry/PEP 621 config, dependencies, `[dependency-groups] dev`
- poetry.lock — locked dependencies (tracked in Git)
- .pylintrc — Pylint config (max line length 120)
- .vscode/settings.json — points VS Code at the Poetry `.venv` interpreter
- .gitignore, .gitattributes — ignore rules; LF line endings preferred
- CHANGELOG.md — Keep a Changelog format
- README.md — badges (license, version, Python, PyPI), setup and dev commands
- LICENSE — MIT

## Note-taking

- After each task, log any correction, preference, or pattern learned.
- Write to the matching docs file's "Session learnings" section; if none fits, add to this file. One dated line, plain language, e.g. "Team prefers dataclasses for parsed results (learned 3/15)".
- 3+ related notes: create a new `docs/` file, move the notes there, update the Tree. Keep this file under 100 lines.

## Session learnings

- The changed-path feature is library-only; callers pass the base directory as an optional function argument (learned 12/24/2026).
- The `base_dir` input is delimiter agnostic and is normalized to the OS separator when used; tests patch `os.sep` to cover Windows and POSIX (learned 12/24/2026).

