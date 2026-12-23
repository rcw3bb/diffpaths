# Implementation Plan: Diff File Paths Extraction

**Branch**: `main` | **Date**: 2026-12-24 | **Spec**: [spec.md](./spec.md)

## Summary

Deliver a Python library function that reads a Git diff file and returns added, modified, and deleted paths, optionally prefixed by a caller-provided base directory. Use Python's standard library for file access and parsing, with no new runtime dependencies; expose behavior through the `diffpaths` package and validate it with focused tests covering Git diff metadata, path handling, and invalid inputs.

## Technical Context

**Language/Version**: Python 3.14+

**Primary Dependencies**: Standard library for diff parsing and path/file operations; existing package dependencies remain unchanged

**Storage**: Local diff file input; no persistent storage

**Testing**: Pytest and pytest-cov; Black and Pylint per repository quality gates

**Target Platform**: Platforms supported by Python 3.14+

**Project Type**: Python library

**Performance Goals**: Process a deterministic 10,000-entry diff in a median under 5 seconds across five runs; record validation-runner details and time file reading and processing (SC-003)

**Constraints**: Preserve diff path spelling and order without filesystem resolution; tolerate invalid UTF-8 bytes outside valid UTF-8 path headers; avoid duplicate paths within each change type; base-directory prefixing adds one path separator

**Scale/Scope**: One input diff file per function call; output has three lists (added, modified, deleted); no CLI or persistent state

## Constitution Check

**Pre-design gate: PASS**

- Source and tests will follow the existing `diffpaths/` and mirrored `tests/` layout.
- Remain on Python 3.14+, Poetry, existing dependencies, and tracked lockfile; no dependency addition is planned.
- Production API will use type hints, docstrings, standard naming, and `collections.abc` abstract types as required.
- Read diff text as UTF-8 and follow existing logging/configuration conventions if logging is needed; no secrets or environment configuration are introduced.
- Add focused tests and run the prescribed coverage, Black, and Pylint checks.
- Update directly related package documentation and `AGENTS.md` tree when new files are added.
- No version change or protected-file change is planned.

No constitution gate violations or unjustified complexity identified.

## Project Structure

### Documentation (this feature)

```text
specs/001-diff-file-paths/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── library-api.md
```

### Source Code (repository root)

```text
diffpaths/
├── __init__.py
├── logging.ini
└── paths.py

tests/
├── test_init.py
└── test_paths.py
```

**Structure Decision**: Add `diffpaths/paths.py` with the public `extract_changed_paths` function, export it from `diffpaths/__init__.py`, and cover it in `tests/test_paths.py`. Keep package initialization behavior intact and do not add a CLI.

## Complexity Tracking

No constitution exceptions or additional architectural components are required.

## Phase 0: Research

See [research.md](./research.md). Requirements and implementation constraints are sufficiently specified; no external research or technology selection is required.

## Phase 1: Design & Contracts

- [Data model](./data-model.md): diff input, change categories, and returned path lists.
- [Library API contract](./contracts/library-api.md): required diff path and optional base-directory argument.
- [Quickstart validation guide](./quickstart.md): focused behavior checks and repository quality commands.

**Post-design gate: PASS** — proposed design uses only existing package structure and standard-library functionality, introduces no dependencies, and has testable acceptance conditions.
