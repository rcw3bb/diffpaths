---

description: "Implementation tasks for diff file paths extraction"
---

# Tasks: Diff File Paths Extraction

**Input**: Design documents from `specs/001-diff-file-paths/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: Included because the project constitution requires behavior changes to be covered by tests. Write each story's tests before its implementation and confirm they fail for the missing behavior.

**Organization**: Tasks are grouped by user story so each increment can be implemented and reviewed independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Tasks touch different files and can proceed independently.
- **[Story]**: User-story traceability label; setup, foundational, and polish tasks omit it.
- Every task names the file or files to change.

## Phase 1: Setup

**Purpose**: Create the feature's package and mirrored test-module scaffolding.

- [X] T001 [P] Create the documented module scaffold in `diffpaths/paths.py`, following the author and since-version conventions in `AGENTS.md`.
- [X] T002 [P] Create the documented test-module scaffold in `tests/test_paths.py`, following the existing conventions in `tests/test_init.py`.

## Phase 2: Foundational

**Purpose**: Establish blocking shared infrastructure before user-story implementation.

No separate foundational work is required: the Poetry package, test runner, package initialization, logging configuration, and test conventions already exist. Complete Phase 1 before starting the user stories.

## Phase 3: User Story 1 - List changed files grouped by change type (Priority: P1) - MVP

**Goal**: Provide a library function that reads a diff and returns ordered added, modified, and deleted path lists.

**Independent Test**: Pass a diff with an added, modified, and deleted file and confirm the public result has exactly those paths under all three keys. Also cover empty/unrecognized diffs, relative and absolute diff-file paths, duplicate hunks, rename/mode/binary changes, and paths with spaces or non-ASCII characters.

### Tests for User Story 1

- [X] T003 [US1] Add focused tests for add/modify/delete classification, all result keys, empty/unrecognized diffs, rename/mode-only/binary entries, path-marker removal without filesystem resolution, order/deduplication, spaces/non-ASCII names, LF/CRLF, invalid UTF-8 bytes outside path headers, and relative/absolute input paths in `tests/test_paths.py`.

### Implementation for User Story 1

- [X] T004 [US1] Implement standard Git diff file-entry parsing that tolerates invalid UTF-8 bytes outside valid UTF-8 path headers, and expose `extract_changed_paths` from `diffpaths/paths.py` and `diffpaths/__init__.py`; satisfy `data-model.md` constraints for `Diff File.contents`, `Changed File.path`, `Changed File.change_type`, `Changed File.position`, and `Change Result.added`, `Change Result.modified`, and `Change Result.deleted`.

**Checkpoint**: The library's core output shape and classification can be exercised independently of base-directory prefixing and invalid-input handling.

## Phase 4: User Story 2 - Prefix file paths with a base directory (Priority: P2)

**Goal**: Let callers optionally prefix every returned path with the supplied base directory.

**Independent Test**: Call the library with and without `base_dir`; every category is prefixed when supplied, no category is prefixed when omitted, and trailing separators do not create a doubled or missing join separator.

### Tests for User Story 2

- [X] T005 [US2] Add tests for omitted and supplied `base_dir`, prefixing paths across all categories, and base directories with or without a trailing separator in `tests/test_paths.py`.

### Implementation for User Story 2

- [X] T006 [US2] Apply the optional base-directory prefix with exactly one separator in `diffpaths/paths.py`, preserving the diff path remainder and leaving paths unprefixed when omitted; satisfy `data-model.md` constraints for `Diff File.base_directory` and the `Change Result.added`, `Change Result.modified`, and `Change Result.deleted` paths.

**Checkpoint**: Base-directory behavior is independently covered for prefixed and unprefixed calls.

## Phase 5: User Story 3 - Clear feedback on invalid input (Priority: P3)

**Goal**: Ensure callers receive clear errors for a missing required diff path or an invalid file path, not a successful empty result.

**Independent Test**: Omit the required argument, supply a nonexistent path, and supply a directory; each call fails clearly and returns no partial result.

### Tests for User Story 3

- [X] T007 [US3] Add tests asserting `TypeError` for an omitted required argument, `FileNotFoundError` for a nonexistent diff path, `IsADirectoryError` for a directory path, and `ValueError` for another existing non-regular path in `tests/test_paths.py`; use a native fixture where available or a portable mocked file-type result.

### Implementation for User Story 3

- [X] T008 [US3] Validate that the required input identifies an existing regular file and raise `FileNotFoundError` for a missing path, `IsADirectoryError` for a directory, or `ValueError` for another existing non-regular path, identifying the path in each error; the required-argument signature must produce `TypeError` when omitted. Satisfy `data-model.md` constraints for `Diff File.path`.

**Checkpoint**: Invalid inputs are distinguishable from valid empty or unrecognized diff files.

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Update user-facing documentation and run the complete validation gates.

- [X] T009 [P] Document library usage and the `extract_changed_paths` API in `README.md`, add an Unreleased entry to `CHANGELOG.md`, and update the package/test tree in `AGENTS.md`.
- [X] T010 Run the quickstart scenarios in `specs/001-diff-file-paths/quickstart.md`; run coverage with `poetry run pytest --cov=diffpaths tests --cov-report html`, formatting with `poetry run black diffpaths`, and linting with `poetry run pylint diffpaths`; fix any failures in `diffpaths/paths.py`, `diffpaths/__init__.py`, or `tests/test_paths.py`, confirm at least 80% coverage and Pylint 10/10, and perform the five-run 10,000-entry benchmark while recording the required runner details and median.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No prerequisites; T001 and T002 can run in parallel.
- **Foundational (Phase 2)**: No separate tasks; the existing project infrastructure is sufficient once setup scaffolding is present.
- **User Stories (Phases 3–5)**: Depend on setup. Implement in priority order because each story extends the same public function and test module.
- **Polish (Phase 6)**: Documentation can be prepared independently from implementation after the API contract is fixed. Full validation depends on all story implementations and documentation being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Starts after setup; no dependency on another story.
- **User Story 2 (P2)**: Requires the core public function from US1.
- **User Story 3 (P3)**: Requires the public function from US1. Execute after US2 to avoid concurrent edits to the shared `diffpaths/paths.py` and `tests/test_paths.py`; there is no behavioral dependency on US2.

### Task Dependency Graph

```text
T001 ─┐
      ├─> T003 -> T004 -> T005 -> T006 -> T007 -> T008 ─┐
T002 ─┘                                                  ├─> T010
T009 (independent after the API contract is fixed) ─────┘
```

### Within Each User Story

- Add and run the story tests before implementation.
- Complete implementation in `diffpaths/paths.py` (and package export for US1) before advancing to the next story.
- The tests and implementation tasks are sequential; do not mark them parallel because the tests must demonstrate the missing behavior before code is added.

### Parallel Opportunities

- T001 and T002 touch separate scaffold files and can run in parallel.
- T009 documentation updates touch files separate from the implementation and can run alongside user-story work once the API contract is fixed.
- No user-story test/implementation pair is parallelizable under the test-first workflow and shared-file layout.

## Parallel Execution Examples

### Setup

```text
Task: T001 Create diffpaths/paths.py module scaffold
Task: T002 Create tests/test_paths.py test scaffold
```

These can be assigned concurrently because they create distinct files.

### User Stories 1–3

For each story, add and run its tests first, then implement the behavior. The tasks update the shared `tests/test_paths.py` and `diffpaths/paths.py`, so no parallel execution within or across these story phases is safe.

### Documentation

```text
Task: T009 Update README.md, CHANGELOG.md, and AGENTS.md
Task: Continue the current story implementation in diffpaths/paths.py and tests/test_paths.py
```

These can proceed concurrently after the API shape is fixed because their files do not overlap.

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete setup scaffolding.
2. Add and run the US1 tests before implementation.
3. Implement and export the core extraction function.
4. Validate the US1 independent test and confirm the result contains all three keys.

### Incremental Delivery

1. Deliver US1 for core file classification.
2. Add US2 optional base-directory prefixing and independently validate its separator behavior.
3. Add US3 invalid-input errors and independently validate that invalid paths do not return empty results.
4. Update documentation and run all project quality gates and the performance scenario.

## Notes

- `[P]` is reserved for tasks with no dependency and distinct files.
- `[US1]`, `[US2]`, and `[US3]` map to the prioritized stories in `spec.md`.
- `data-model.md` is canonical for the cited field constraints.
- Task descriptions name required paths so they can be executed directly from the design documents.

## Phase 7: Convergence

- [X] T011 Correct timestamped unified-diff headers in `diffpaths/paths.py` and add a regression test in `tests/test_paths.py` so ---/+++ timestamps are excluded while preserving the file path (FR-005) (partial)
- [X] T012 Record the validation runner details and five-run 10,000-entry benchmark median in repository validation documentation for `SC-003` and `T010` (SC-003) (partial)
- [X] T013 Review the copy-entry behavior in `diffpaths/paths.py`; remove it or justify and document it as in-scope added behavior, with focused tests in `tests/test_paths.py` (FR-002) (unrequested)
