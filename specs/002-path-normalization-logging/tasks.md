# Tasks: Path Normalization, Logging, and Change-Type Enum

**Input**: Design documents from `/specs/002-path-normalization-logging/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/library-api.md](./contracts/library-api.md), [quickstart.md](./quickstart.md)

**Tests**: Included. Constitution V requires every behavior change to be covered by tests in the mirrored `tests/` layout (coverage ≥ 80%).

**Organization**: Tasks are grouped by user story. Every path-handling task reads `os.sep` at call time so tests can simulate both Windows and POSIX with `monkeypatch.setattr(os, "sep", ...)` (research R2). New modules, classes and functions need docstrings with `Author: Ron Webb` and `Since:` per Constitution VI.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User story the task belongs to (US1, US2, US3)

## Phase 1: Setup

- [X] T001 Record a green baseline by running `poetry run pytest --cov=diffpaths tests`, `poetry run black --check diffpaths tests`, and `poetry run pylint diffpaths` from the repository root

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Package-root change that US2 (export) and US3 (logger) both depend on.

- [X] T002 In `diffpaths/__init__.py`, move the `from .paths import extract_changed_paths` import below the `_bootstrapper.setup()` / `CONF_DIR = ...` block so `CONF_DIR` exists before `diffpaths/paths.py` is imported (research R3); add a `# pylint: disable=wrong-import-position` on that import and keep `__all__` and metadata unchanged; run `tests/test_init.py` to confirm the bootstrap behavior is intact

**Checkpoint**: Package still imports and existing tests pass.

---

## Phase 3: User Story 1 - Paths use the operating system's separator (Priority: P1) 🎯 MVP

**Goal**: Every returned path and the optional `base_dir` use the OS directory/file delimiter; `base_dir` input is delimiter agnostic.

**Independent Test**: Process a diff changing `src/pkg/a.txt` with `os.sep` patched to `\` and to `/`, with and without a mixed-delimiter `base_dir`; every returned path uses only that separator.

### Tests for User Story 1

- [X] T003 [US1] In `tests/test_paths.py`, add tests that `ADDED`/`MODIFIED`/`DELETED` paths and both sides of a rename are converted to `\` when `os.sep` is `\` and left unchanged when `os.sep` is `/` (a backslash inside a diff path stays a file-name character on `/`), that a Git-quoted path with escaped characters (for example `"dir/caf\303\251.txt"`) is normalized after decoding, and that paths differing only by delimiter style are reported once per change type in first-seen order (FR-001, FR-004; spec scenarios 1, 2, 6, 7)
- [X] T004 [US1] In `tests/test_paths.py`, add parametrized tests for `base_dir` per [data-model.md](./data-model.md) `Base Directory`: mixed delimiters (`C:\work/repo`), backslash-only on `os.sep == "/"` (`work\repo` → `work/repo/...`), repeated delimiters (`work//repo`), trailing delimiter, `Path` input, relative (`.`, `..\repo`) kept relative, empty string and `None` meaning no prefix, root bases (`/` and `C:\`), and a leading `\\server\share` preserved only when `os.sep` is `\` (FR-002, FR-003)

### Implementation for User Story 1

- [X] T005 [US1] In `diffpaths/paths.py`, replace `_join_base_dir` with private helpers `_normalize_path` (see [data-model.md](./data-model.md) `Collected Path`: only `/` → `os.sep` when `os.sep` is `\`) and `_normalize_base_dir` (see `Base Directory`: treat `/` and `\` as delimiters, replace with `os.sep`, collapse runs, strip trailing delimiters, keep a leading double delimiter only when `os.sep` is `\`), plus a small join helper adding exactly one `os.sep`; no `pathlib`/`normpath` usage (research R2, R4)
- [X] T006 [US1] In `extract_changed_paths` in `diffpaths/paths.py`, normalize each path before inserting it into the de-duplication mapping and normalize `base_dir` once before building the result; treat empty or `None` `base_dir` as no prefix; keep each list free of duplicates in first-seen order per [data-model.md](./data-model.md) `Result` (depends on T005)
- [X] T007 [US1] Update existing expectations in `tests/test_paths.py` that assume forward-slash output or `/`-joined `base_dir` so they build expected values with `os.sep` (or patch `os.sep`) and still pass on Windows and POSIX (depends on T006)

**Checkpoint**: US1 is functional and independently testable; all tests pass.

---

## Phase 4: User Story 2 - Change types are an exposed enumeration (Priority: P2)

**Goal**: `ChangeType` (`ADDED`, `MODIFIED`, `DELETED`) is importable from `diffpaths` and keys the result, with text lookups still working.

**Independent Test**: `from diffpaths import ChangeType`; `result[ChangeType.ADDED] == result["added"]`; an empty diff yields all three keys.

### Tests for User Story 2

- [X] T008 [P] [US2] Create `tests/test_change_type.py` (mirrored layout, header with `Author: Ron Webb`) asserting `ChangeType` has exactly the members and values listed in [data-model.md](./data-model.md) `ChangeType`, that each member equals and hashes like its text, and that `diffpaths.ChangeType` is the same object (FR-005, FR-007)
- [X] T009 [US2] In `tests/test_paths.py`, add tests that the result keys are exactly the three `ChangeType` members in definition order, that `result[ChangeType.X]` and `result["x"]` return the same list, and that an empty or unrecognized diff still yields all three keys with empty lists (FR-006)

### Implementation for User Story 2

- [X] T010 [P] [US2] Create `diffpaths/change_type.py` with module/class docstrings (`Author: Ron Webb`, `Since: 1.0.0`) defining `ChangeType(StrEnum)` with members and values exactly as in [data-model.md](./data-model.md) `ChangeType` (research R1)
- [X] T011 [US2] In `diffpaths/paths.py`, remove the `ADDED`/`MODIFIED`/`DELETED` string constants, import `ChangeType` relatively, use it for `_FileEntry.kind`, `_apply_header_line`, `_classify`, and the `found` mapping, and change the return annotation and docstring to `dict[ChangeType, list[str]]`, always building all three keys in the order defined by [data-model.md](./data-model.md) `Result` (depends on T010)
- [X] T012 [US2] In `diffpaths/__init__.py`, import `ChangeType` from `.change_type`, add `"ChangeType"` to `__all__`, and extend `tests/test_init.py` to assert the export (depends on T010, T002)

**Checkpoint**: US1 and US2 both work; existing text-keyed tests still pass unchanged.

---

## Phase 5: User Story 3 - Debug logging of processing (Priority: P3)

**Goal**: Debug logs describe processing; failures are logged before the unchanged exceptions are raised; results are unaffected.

**Independent Test**: With `caplog` at DEBUG for `diffpaths.paths`, processing a diff logs the diff file, base directory, each path with its change type, and totals; a missing file logs an ERROR and still raises `FileNotFoundError`.

### Tests for User Story 3

- [X] T013 [US3] In `tests/test_paths.py`, add `caplog` tests (using `caplog.set_level(logging.DEBUG, logger="diffpaths.paths")`) that assert the debug records for diff file, normalized base directory (and "none" when absent), each path with its `ChangeType`, and per-type totals; that missing-file, directory, and non-regular-file inputs each log an ERROR record and still raise the documented exceptions; that results are identical with DEBUG enabled and disabled, and that a path containing unusual characters (for example a replacement character from invalid bytes, or non-ASCII names) is logged without raising and without changing the result (FR-008, FR-009, FR-010; spec edge case on logging)

### Implementation for User Story 3

- [X] T014 [US3] In `diffpaths/paths.py`, add `from . import CONF_DIR`, `from logenrich import setup_logger`, and a module logger `_LOGGER = setup_logger(__name__, conf_dir=CONF_DIR)` (Constitution IV; research R3)
- [X] T015 [US3] In `extract_changed_paths` in `diffpaths/paths.py`, add `_LOGGER.debug` calls with lazy `%s` arguments for the diff file read, the normalized base directory or its absence, each collected path with its change type, and the totals per change type (research R5) (depends on T014, T006, T011)
- [X] T016 [US3] In `_validate_diff_file` in `diffpaths/paths.py`, call `_LOGGER.error` with the offending path immediately before each existing `raise`, leaving exception types and messages unchanged (depends on T014)

**Checkpoint**: All three stories work independently and together.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T017 [P] Add the OS-delimiter normalization, the exported `ChangeType` enum, and the debug logging as entries under the existing `1.0.0` section of `CHANGELOG.md` (1.0.0 is not yet released, so no new section); do not change version numbers (research R7); the `1.0.0` heading date is updated to the actual release date at release time, not in this task
- [X] T018 [P] Update the Tree in `AGENTS.md` (add `diffpaths/change_type.py` and `tests/test_change_type.py`, update the `paths.py` and `__init__.py` descriptions) and update `README.md` only if it documents the return keys or `base_dir` behavior
- [X] T019 Run `poetry run black diffpaths tests`, `poetry run pylint diffpaths` (must score 10/10), and `poetry run pytest --cov=diffpaths tests --cov-report html` (coverage ≥ 80%) and fix any findings; FR-011 is verified by the unchanged 001 tests in `tests/test_paths.py` continuing to pass
- [X] T020 Walk through [quickstart.md](./quickstart.md) scenarios 1-5 against the real implementation (including the DEBUG log check against the bootstrapped `logging.ini` copy, not the repository file) and confirm the 10,000-entry benchmark from feature 001 still has a median under 5 seconds

---

## Dependencies & Execution Order

- **Phase 1 → Phase 2 → stories**: T001 then T002 block everything else.
- **US1 (P1)** needs only Phase 2. **US2 (P2)** and **US3 (P3)** also need Phase 2; all three edit `diffpaths/paths.py`, so implementation tasks (T005-T007, T011, T014-T016) run sequentially in priority order even though the stories are logically independent. T015 depends on T006 and T011 because it logs normalized paths and `ChangeType` values.
- **Polish (Phase 6)** after all desired stories; T019 after T017/T018.

### Parallel Opportunities

- T008 and T010 (different files) and T017 with T018 are marked [P]; tests in `tests/test_paths.py` (T003, T004, T007, T009, T013) are written sequentially.
- T008 (separate file) can proceed while US1 implementation is under way.

```text
# Example: US2 kick-off
Task: "Create tests/test_change_type.py (T008)"
Task: "Create diffpaths/change_type.py (T010)"
```

## Implementation Strategy

- **MVP**: Phases 1-3 (US1) deliver the OS-delimiter normalization on its own.
- **Incremental**: add US2 (enum), then US3 (logging); run the full checks (T019) after each story and stop at any checkpoint to validate.

---

## Phase 7: Convergence

- [X] T021 Extend `tests/test_init.py` with a test asserting `diffpaths.ChangeType` is exported from the package and listed in `diffpaths.__all__`, as the plan's Source Code layout and T012 call for (partial; per plan: Project Structure, T012)
- [X] T022 In `diffpaths/paths.py`, log at DEBUG each diff path whose OS-normalized form differs from the path written in the diff (original and normalized spelling), with a `caplog` test in `tests/test_paths.py` using `os.sep` patched to `\`, so the log shows how paths were normalized (partial; per US3 description)
- [X] T023 In `diffpaths/paths.py`, change the `_classify` return annotation from `list[tuple[str, str]]` to `list[tuple[ChangeType, str]]` so the type hint matches the `ChangeType` values it returns (partial; per Constitution III)
