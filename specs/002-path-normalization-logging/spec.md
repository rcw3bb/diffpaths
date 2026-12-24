# Feature Specification: Path Normalization, Logging, and Change-Type Enum

**Feature Branch**: `002-path-normalization-logging`

**Created**: December 24, 2026

**Status**: Draft

**Input**: User description: "Create in the current workspace. Add logging to help on debugging. The file collected must be normalized to have the directory/file delimiter based on OS. The optional base_dir must also be normalized to have the delimiter based on OS. The ADDED, MODIFIED, and DELETED must be an enum and exposed."

## Clarifications

### Session 2026-12-24

- Q: How should the optional base directory be accepted and normalized? → A: The input is delimiter agnostic (forward slashes, backslashes, or a mix are all accepted on any operating system) and is normalized to the operating system's delimiter when used.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Paths use the operating system's separator (Priority: P1)

A developer calling the library receives changed file paths. Diff files always write paths with forward slashes, but the developer wants each returned path to use the directory/file delimiter of the operating system they are running on, so the paths can be used directly with that system's tools and file lookups. The same applies when an optional base directory is supplied: it may be written with any delimiter style (forward slashes, backslashes, or a mix) regardless of the operating system, and it is normalized to the operating system's delimiter when combined with each path.

**Why this priority**: This is the core behavior change; the current output mixes delimiters and is not directly usable on systems that do not use forward slashes.

**Independent Test**: Process a diff that changes `src/pkg/a.txt` with and without a base directory written using mixed delimiters; every returned path uses only the running operating system's delimiter.

**Acceptance Scenarios**:

1. **Given** a diff that adds `src/pkg/a.txt` and the caller is on an operating system whose delimiter is a backslash, **When** processed without a base directory, **Then** the added path is `src\pkg\a.txt`.
2. **Given** the same diff on an operating system whose delimiter is a forward slash, **When** processed, **Then** the added path is `src/pkg/a.txt`.
3. **Given** a base directory written with mixed delimiters (for example `C:\work/repo`), **When** processed, **Then** the base directory part of every returned path uses only the operating system's delimiter.
4. **Given** a base directory written only with backslashes (for example `work\repo`) on an operating system whose delimiter is a forward slash, **When** processed, **Then** it is accepted and every returned path begins with `work/repo/`.
5. **Given** a base directory that ends with a delimiter, **When** processed, **Then** exactly one delimiter separates the base directory from the file path.
6. **Given** paths in all three change types (added, modified, deleted, including renames), **When** processed, **Then** every returned path in every category is normalized.
7. **Given** two diff entries whose paths differ only by delimiter style, **When** processed, **Then** they are reported once per change type with no duplicates, as before.

---

### User Story 2 - Change types are an exposed enumeration (Priority: P2)

A developer wants to refer to the three change categories (added, modified, deleted) by name instead of typing literal text. The library exposes these three categories as an enumeration that can be imported from the package, and the returned dictionary is keyed by them.

**Why this priority**: It makes consuming the result safer and more discoverable, but the result is already usable without it.

**Independent Test**: Import the enumeration from the package, look up each category in a result, and confirm the lookups return the expected path lists.

**Acceptance Scenarios**:

1. **Given** the installed package, **When** a developer imports the change-type enumeration from the package, **Then** it contains exactly ADDED, MODIFIED, and DELETED.
2. **Given** a processed diff, **When** the developer indexes the result using each enumeration member, **Then** each lookup returns that category's list of paths.
3. **Given** existing code that indexes the result with the plain texts `added`, `modified`, and `deleted`, **When** it runs against the new version, **Then** it keeps working unchanged.
4. **Given** a diff with no changes, **When** processed, **Then** all three enumeration members are still present as keys with empty lists.

---

### User Story 3 - Debug logging of processing (Priority: P3)

A developer troubleshooting an unexpected result wants to see what the library did: which diff file was read, which base directory was applied, how each entry was classified, and how paths were normalized. The library writes this information to its log at debug level, and reports problems (such as an invalid diff file path) in the log before raising the error.

**Why this priority**: Supports troubleshooting but does not alter results.

**Independent Test**: Process a diff with debug logging enabled and confirm the log contains the diff file, base directory, per-category counts, and per-path classification messages; process a missing file and confirm the failure is logged.

**Acceptance Scenarios**:

1. **Given** debug logging is enabled, **When** a diff is processed, **Then** the log records the diff file location, the normalized base directory (if any), and the number of paths found per change type.
2. **Given** debug logging is enabled, **When** a diff is processed, **Then** the log records each collected path with its change type.
3. **Given** a diff file path that does not exist, is a directory, or is not a regular file, **When** processed, **Then** the problem is logged and the same error as before is still raised to the caller.
4. **Given** default logging settings, **When** a diff is processed, **Then** results are identical to when debug logging is enabled and no output appears on the console unless the existing logging setup already writes there.

---

### Edge Cases

- A base directory containing both forward and backward slashes, or repeated delimiters (for example `repo//sub`): accepted on any operating system and normalized so only single OS delimiters appear.
- A base directory that is empty or not supplied: paths are normalized without any prefix.
- A base directory starting with a double delimiter on Windows (a network share such as `\\server\share`): the leading pair is kept so the location stays valid.
- A path containing a backslash character inside a diff on an operating system where backslash is not a delimiter: treated as part of the file name, not converted.
- A relative base directory (for example `.` or `..\repo`): kept relative, only its delimiters are normalized.
- Paths that Git quoted because of special characters: normalized after being decoded.
- A logged path or base directory containing unusual characters: logging must never cause processing to fail.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST return every collected path (added, modified, deleted, and both sides of a rename) using the directory/file delimiter of the operating system it runs on.
- **FR-002**: The system MUST accept the optional base directory with forward slashes, backslashes, or a mix on any operating system, and MUST normalize it to the operating system's delimiter when combining it with collected paths.
- **FR-003**: The system MUST separate the base directory and each path with exactly one delimiter regardless of trailing delimiters on the base directory.
- **FR-004**: The system MUST keep returning each path at most once per change type, in first-seen order, after normalization.
- **FR-005**: The system MUST expose an enumeration with exactly the members ADDED, MODIFIED, and DELETED, importable from the package.
- **FR-006**: The returned dictionary MUST contain all three change types as keys, keyed by the enumeration members, even when no paths are found.
- **FR-007**: Existing callers indexing the result by the plain texts `added`, `modified`, and `deleted` MUST continue to work unchanged.
- **FR-008**: The system MUST write debug-level log messages covering the diff file read, the base directory applied, each collected path with its change type, and the totals per change type.
- **FR-009**: The system MUST log invalid diff file conditions (missing, directory, not a regular file) before raising the same errors as before.
- **FR-010**: Logging MUST NOT change returned results or raised errors, and MUST use the project's existing logging configuration.
- **FR-011**: All behavior from the previous feature that is not changed here (parsing, classification, rename handling, ordering, error types) MUST be preserved.

### Key Entities

- **Change Type**: One of ADDED, MODIFIED, or DELETED; names the category a changed file belongs to and is the key of the result.
- **Collected Path**: A file location from the diff, normalized to the operating system's delimiter and optionally prefixed with the normalized base directory.
- **Base Directory**: Optional location prepended to every collected path, normalized to the operating system's delimiter.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of returned paths, across all change types, use only the running operating system's delimiter between directories and file names (a backslash that is part of a file name on a forward-slash system is not a delimiter).
- **SC-002**: 100% of base directories written with forward, backward, mixed, or repeated delimiters produce correctly joined paths with a single delimiter at the join.
- **SC-003**: A developer can reference all three change categories by name from the package without typing literal category text, and existing text-based lookups still succeed in 100% of cases.
- **SC-004**: With debug logging enabled, the log alone shows the diff file, the base directory, and the change type of every collected path.
- **SC-005**: Every invalid diff file scenario leaves a log entry, and 100% of previously documented errors are still raised.

## Assumptions

- This enhances the existing library-only changed-path feature (`specs/001-diff-file-paths`); no command-line entry point is added.
- "Operating system delimiter" means the delimiter of the platform the library runs on at call time, not a configurable option.
- Normalization changes only delimiters; it does not resolve relative segments, make paths absolute, or check that files exist.
- Backslashes inside paths read from a diff are treated as delimiters only on operating systems where backslash is the delimiter; the base directory input is delimiter agnostic and always treats both forward slashes and backslashes as delimiters.
- The enumeration members compare equal to their previous plain-text values so existing text-based lookups keep working.
- Logging uses the project's existing logging setup and log file; no new logging configuration options are introduced.
- Invalid-input failures are logged at error level, so they also appear wherever the existing logging setup writes error messages.
- "Delimiter" and "separator" both mean the operating system's directory/file separator.
- On Windows, returned paths intentionally contain backslashes, because they follow the operating system's delimiter.
