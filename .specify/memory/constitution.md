<!--
Sync Impact Report
- Version change: template (unversioned) -> 1.0.0
- Modified principles: none (initial constitution)
- Added principles:
  - I. Package and Source Layout
  - II. Dependency and Runtime Discipline
  - III. Code Design and Type Safety
  - IV. Logging and Configuration
  - V. Testing and Quality Gates
  - VI. Documentation and Repository Hygiene
  - VII. Change and Release Discipline
- Added sections: Engineering Constraints; Development Workflow
- Removed sections: placeholder principle and section names
- Follow-up TODOs: TODO(RATIFICATION_DATE): determine the original adoption date.
-->

# diffpaths Constitution

## Core Principles

### I. Package and Source Layout
The package MUST use `diffpaths/` for production modules and `tests/` for mirrored
`test_*.py` modules. New package modules MUST be placed in `diffpaths/`; package code
MUST use relative imports. The public package metadata in `diffpaths/__init__.py`
MUST remain the source of `__app_name__`, `__version__`, and `CONF_DIR`.

### II. Dependency and Runtime Discipline
The project MUST target Python 3.14 or newer and MUST remain managed through Poetry
with PEP 621 metadata in `pyproject.toml`. Dependencies MUST be added through
`poetry add` or `poetry add --dev`; dependency declarations MUST preserve the
`"name (>=x.y.z,<next.0.0)"` format. `poetry.lock` MUST remain tracked.

### III. Code Design and Type Safety
Implementation MUST follow SOLID, DRY, composition over inheritance, and dependency
injection where applicable. Large methods MUST be decomposed into small private
methods whose names begin with `_`. Production code MUST use snake_case variables and
methods, PascalCase classes, UPPER_CASE constants, type hints for every argument and
return value, and abstract types from `collections.abc` rather than `typing`. Code
comments MUST be limited to clarification that the implementation does not provide
by itself.

### IV. Logging and Configuration
Logging MUST use `logenrich.setup_logger(<LOGGER_NAME>, conf_dir=CONF_DIR)`, with
`CONF_DIR` sourced from `diffpaths/__init__.py`. Configuration and logger setup MUST
preserve `diffpaths/logging.ini` in the shared gist layout, changing only the log
filename to `diffpaths.log`. Environment values MUST be loaded through `python-dotenv`,
and `.env`, logs, and secrets MUST never be committed. Text files MUST be opened with
`encoding="utf-8"` so diff content with unusual bytes is handled consistently.

### V. Testing and Quality Gates
Behavior changes MUST be covered by tests in the mirrored `tests/` structure. The
project MUST maintain at least 80% coverage and pass the targeted test suite, full
coverage command, Black, and Pylint at 10/10 before completion. Validation MUST
include `poetry run pytest --cov=diffpaths tests --cov-report html`.

### VI. Documentation and Repository Hygiene
Every module, class, and method MUST have a docstring. Modules MUST identify the
author as Ron Webb and state the project `since` version. New classes and methods in
existing modules MUST also identify the author and `since` when the project version
is not 1.0.0. The repository Tree in `AGENTS.md` MUST be updated when files are
created or discovered. Documentation, names, imports, formatting, and line endings
MUST follow the repository conventions.

### VII. Change and Release Discipline
Version changes MUST update `pyproject.toml`, `diffpaths/__init__.py`,
the README badge, and `CHANGELOG.md` together. `diffpaths/logging.ini`,
`.pylintrc`, `.gitattributes`, `LICENSE`, and `[tool.poetry]` packaging settings
MUST NOT be changed casually; protected files require explicit approval, and
`diffpaths/logging.ini` MUST preserve its shared layout.

## Engineering Constraints

- Development tools MUST include Black, Pylint, Pytest, and Pytest-Cov.
- Code MUST use LF line endings where repository conventions apply.
- Diff file parsing MUST tolerate odd text bytes and preserve clear file-path output.

## Development Workflow

- Implementation MUST begin by inspecting the relevant package and test patterns.
- Dependency changes MUST use Poetry and MUST be followed by test validation.
- Formatting MUST be run with Black, and linting MUST be run with Pylint before
  finalizing code changes.
- Tests MUST be run before completion, with coverage retained at or above 80%.
- Directly related documentation and changelog material MUST be updated with the
  implementation or release change.
- Review MUST verify compliance with these principles and explicitly justify any
  exception or complexity added to the project.

## Governance

This Constitution supersedes conflicting repository practice. Amendments MUST document
the motivation, update the constitution version and amendment date, and identify
principles, sections, or governance behavior affected. Reviewers MUST verify all pull
requests against these principles; Pylint 10/10, tests, coverage, formatting, and
dependency rules are release gates.

Semantic versioning MUST govern constitution changes: MAJOR for incompatible
governance or principle removals or redefinitions, MINOR for new or materially
expanded principles or sections, and PATCH for clarifications or wording-only changes.
The Sync Impact Report MUST accompany every amendment and be removed before commit.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): determine the original adoption date. | **Last Amended**: 2026-12-24
