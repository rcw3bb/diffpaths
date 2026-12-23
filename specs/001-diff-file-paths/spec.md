# Feature Specification: Diff File Paths Extraction

**Feature Branch**: `001-diff-file-paths`

**Created**: December 24, 2026

**Status**: Draft

**Input**: User description: "In the current workspace, an app that accepts a mandatory positional parameter accepting a diff file that can be relative or absolute path. From the diff file, return all the added, modified, and deleted files as dictionary where the values are the files. If an optional --base-dir was provided the collected files must be prefixed with it."

## Clarifications

### Session 2026-12-24

- Q: How is the base directory supplied when the feature is used as a library? → A: As an optional parameter of the library function (the original `--base-dir` wording maps to this parameter).
- Q: Should this feature also ship a command-line entry point, or be library-only? → A: Library only; no command line is delivered.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - List changed files grouped by change type (Priority: P1)

A developer calling the library has a diff file and wants to know which files it adds, modifies, and deletes. They pass the diff file location (relative to the current directory or absolute) and receive a dictionary with one entry per change type (added, modified, deleted), where each value is the list of file paths in that category.

**Why this priority**: This is the core value of the feature; without it nothing else is useful.

**Independent Test**: Provide a diff file that adds one file, modifies one file, and deletes one file; the result contains exactly those paths under their respective change types.

**Acceptance Scenarios**:

1. **Given** a diff file that adds `a.txt`, modifies `b.txt`, and deletes `c.txt`, **When** the caller passes the diff file path, **Then** the result is a dictionary with added = [`a.txt`], modified = [`b.txt`], deleted = [`c.txt`].
2. **Given** a diff file path expressed as a relative path, **When** the caller passes it, **Then** it is resolved against the current working directory and processed.
3. **Given** a diff file path expressed as an absolute path, **When** the caller passes it, **Then** it is processed identically to the relative case.
4. **Given** a diff file containing changes of only one type, **When** processed, **Then** the other change types are still present in the result with empty lists.
5. **Given** a diff file with no changes (empty), **When** processed, **Then** all three change types are present with empty lists.
6. **Given** a diff containing invalid UTF-8 bytes outside otherwise valid file-path headers, **When** processed, **Then** those bytes do not prevent extraction of the file paths.

---

### User Story 2 - Prefix file paths with a base directory (Priority: P2)

A developer wants the reported paths to be usable from a different location (for example a repository checkout elsewhere). They optionally pass a base directory, and every reported file path is prefixed with it.

**Why this priority**: Enhances usability of the results but the feature is valuable without it.

**Independent Test**: Run the P1 scenario with a base directory `/repo`; every path in every category begins with `/repo`.

**Acceptance Scenarios**:

1. **Given** a diff that modifies `src/b.txt` and a base directory `/repo`, **When** processed, **Then** the modified list contains `/repo/src/b.txt`.
2. **Given** no base directory, **When** processed, **Then** paths are reported exactly as they appear in the diff (without any diff-side prefixes such as `a/` or `b/`).
3. **Given** a base directory with or without a trailing separator, **When** processed, **Then** the resulting paths are identical (no doubled or missing separators).

---

### User Story 3 - Clear feedback on invalid input (Priority: P3)

A developer who passes a missing diff file path or a path that does not exist gets a clear, actionable error instead of an empty or misleading result.

**Why this priority**: Protects callers from silent failure but does not add core capability.

**Independent Test**: Call the library without the required diff file path, with a non-existent path, with a directory path, and with another existing non-regular path where available; each raises the specified error and returns no result.

**Acceptance Scenarios**:

1. **Given** no diff file path is passed, **When** the library is called, **Then** it raises a distinct error identifying the missing required argument.
2. **Given** a diff file path that does not exist, **When** the library is called, **Then** it raises an error identifying the missing path.
3. **Given** a directory is passed as the diff file path, **When** the library is called, **Then** it raises an error identifying that the path is not a file.
4. **Given** an existing path that is neither a regular file nor a directory is passed as the diff file path, **When** the library is called, **Then** it raises an error identifying the path's unsupported file type.

---

### Edge Cases

- A renamed file: reported as deleted (old path) and added (new path).
- A diff containing multiple hunks or many files for the same path: each file path appears once per change type.
- A new empty file or a pure mode change: still counted (added / modified respectively).
- Binary file changes: classified by change type like any other file.
- File paths containing spaces or non-ASCII characters: reported intact.
- Diff files with Windows (CRLF) or Unix (LF) line endings: processed identically.
- Invalid UTF-8 bytes in diff content outside file-path headers do not prevent extraction of valid file paths; file-path headers are assumed to use valid UTF-8.
- A diff file containing content that is not a recognizable diff: result is all-empty lists.
- A relative diff file path is resolved against the current working directory, not the diff file's own location.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The library MUST provide a function with one required input, the path to a diff file; it MUST accept both relative and absolute paths.
- **FR-002**: The library MUST read the diff file and identify every file that is added, modified, or deleted.
- **FR-003**: The library MUST return a dictionary keyed by change type (`added`, `modified`, `deleted`) whose values are the lists of file paths in that category.
- **FR-004**: The dictionary MUST always contain all three change-type keys, using an empty list when no files match.
- **FR-005**: Reported file paths MUST preserve the relative spelling given by the diff after removing diff-side markers (such as `a/`, `b/`, or `/dev/null`); paths MUST NOT be resolved against the filesystem.
- **FR-006**: The library function MUST accept an optional base directory parameter; when provided, every reported file path MUST be prefixed with that base directory.
- **FR-007**: When no base directory is provided, file paths MUST be reported unprefixed.
- **FR-008**: Prefixing MUST produce exactly one separator between the base directory and the file path regardless of whether the base directory ends with a separator.
- **FR-009**: The library MUST treat a renamed file as a deletion of the old path and an addition of the new path.
- **FR-010**: Each file path MUST appear at most once within a change-type list, preserving the order in which files appear in the diff.
- **FR-011**: The library MUST raise distinct, actionable errors identifying each problem when the required argument is omitted, the path does not exist, the path is a directory, or the path is another non-regular file type.
- **FR-012**: The functionality MUST be delivered as a library only: a function taking the diff file path as a required argument and the base directory as an optional argument, returning the dictionary. No command-line interface is part of this feature.
- **FR-013**: Invalid UTF-8 bytes outside file-path headers MUST NOT prevent extraction of valid UTF-8 file paths; file-path headers are assumed to use valid UTF-8.

### Key Entities *(include if feature involves data)*

- **Diff file**: A text file in Git diff format describing file-level changes.
- **Change type**: One of added, modified, or deleted.
- **Change result**: A dictionary mapping each change type to the list of affected file paths.
- **Base directory**: An optional path prefix applied to every reported file path.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a representative set of diff files, 100% of added, modified, and deleted files are reported under the correct change type, with none missing or duplicated.
- **SC-002**: A developer can obtain the grouped file list from a diff file in a single call, with only one required argument.
- **SC-003**: On the validation runner, a deterministic diff containing 10,000 changed-file entries is processed in a median of under 5 seconds across five runs; validation records the runner's operating system, processor model and core count, available memory, and Python version. Timing includes reading and processing the diff but excludes fixture generation and interpreter startup.
- **SC-004**: With a base directory supplied, 100% of reported paths carry the prefix; without it, 0% do.
- **SC-005**: 100% of invalid-input cases (omitted path, nonexistent path, directory path, and other existing non-regular path) produce their distinct documented error and no partial result.

## Assumptions

- The diff files are in standard Git unified diff format.
- The original request mentions an "app" with a `--base-dir` option; this is interpreted as a library function with an optional base directory parameter, and no command line is delivered.
- Dictionary keys are `added`, `modified`, and `deleted`.
- Renames are expressed as delete + add because only the three change types were requested.
- The base directory is applied as a plain prefix; it is not validated for existence and files are not checked on disk.
- Existing paths must be regular files; directories and other non-regular paths are rejected with distinct errors.
- Paths are reported with forward slashes as they appear in the diff after removing diff markers; they are not resolved against the filesystem. Base-directory joining does not alter the path remainder.
- Diff content outside file-path headers may contain invalid UTF-8 bytes; path headers themselves are assumed to contain valid UTF-8.
- Out of scope: a command-line interface, reading diffs from standard input, generating diffs, fetching file contents, and filtering by file pattern.
