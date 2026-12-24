# Implementation Plan: Path Normalization, Logging, and Change-Type Enum

**Branch**: `002-path-normalization-logging` | **Date**: 2026-12-24 | **Spec**: [spec.md](./spec.md)

## Summary

Enhance `extract_changed_paths` so that every returned path and the optional `base_dir` use the operating system's directory/file delimiter (the `base_dir` input is delimiter agnostic), the three change categories are an exposed string-valued enumeration (`ChangeType`) that keys the result while keeping plain-text lookups working, and processing emits debug logs through the project's existing `logenrich` setup. No new dependencies; parsing and classification logic are untouched.

## Technical Context

**Language/Version**: Python 3.14+

**Primary Dependencies**: Standard library (`enum`, `os`, `re`); existing `logenrich` and `env-dir-bootstrap`; no additions

**Storage**: Local diff file input; log output through the existing `diffpaths/logging.ini` setup

**Testing**: Pytest and pytest-cov; Black and Pylint per repository quality gates

**Target Platform**: Platforms supported by Python 3.14+ (Windows and POSIX behavior both tested)

**Project Type**: Python library

**Performance Goals**: No regression against the 10,000-entry benchmark of feature 001 (median under 5 seconds); per-path debug logging must be skipped cheaply when debug is disabled

**Constraints**: Normalization changes delimiters only (no resolution, no `.`/`..` collapsing, no filesystem access); results and raised errors identical with logging on or off; `diffpaths/logging.ini` not modified. Logging reuses the existing configuration: ERROR entries for invalid diff files also appear on stderr (root level INFO), and importing `diffpaths.paths` configures logging, so `diffpaths.log` is created in the working directory (git-ignored via `*.log`)

**Scale/Scope**: One diff file per call; three result lists; one new module

## Constitution Check

**Pre-design gate: PASS**

- I. New module `diffpaths/change_type.py` with mirrored `tests/test_change_type.py`; relative imports; metadata in `__init__.py` stays the source of `__app_name__`, `__version__`, `CONF_DIR`.
- II. No dependency changes.
- III. Small private helpers (`_normalize_*`), type hints everywhere, `collections.abc` where abstract types are needed, composition over inheritance.
- IV. Logger obtained with `setup_logger(__name__, conf_dir=CONF_DIR)`; `logging.ini` untouched; files opened with `encoding="utf-8"`.
- V. Behavior changes covered by tests; run coverage, Black, Pylint (10/10).
- VI. Docstrings with author Ron Webb and `Since` for new module/functions; update `AGENTS.md` Tree and `CHANGELOG.md`.
- VII. No version change (1.0.0 is unreleased; see research R7); no protected file changed.

**Post-design re-check: PASS** — the only structural change is that `diffpaths/__init__.py` must set `CONF_DIR` before importing `.paths` (research R3); no principle is violated.

## Project Structure

### Documentation (this feature)

```text
specs/002-path-normalization-logging/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── library-api.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
diffpaths/
├── __init__.py         # bootstrap first, then import; exports ChangeType
├── change_type.py      # NEW: ChangeType string enumeration
├── paths.py            # OS-delimiter normalization, ChangeType keys, debug logging
└── logging.ini         # unchanged

tests/
├── test_init.py        # exports ChangeType
├── test_change_type.py # NEW
└── test_paths.py       # normalization, enum keys, logging
```

**Structure Decision**: Single-package library layout already in place; the enum lives in its own module so `paths.py` and the package root both import it without cycles.

## Complexity Tracking

No constitution violations to justify.
