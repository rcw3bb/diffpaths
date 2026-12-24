# Research: Path Normalization, Logging, and Change-Type Enum

## R1. Change-type enumeration

- **Decision**: `ChangeType(StrEnum)` with `ADDED = "added"`, `MODIFIED = "modified"`, `DELETED = "deleted"`, in `diffpaths/change_type.py`, exported from the package.
- **Rationale**: A `StrEnum` member hashes and compares equal to its text, so `result["added"]` and `result[ChangeType.ADDED]` both work (FR-006, FR-007) and the existing string-keyed tests keep passing. Member names match the requester's `ADDED`, `MODIFIED`, `DELETED`.
- **Alternatives**: Plain `Enum` (breaks text lookups); keeping module constants (not an enum); `IntEnum` (loses text compatibility).

## R2. Normalizing diff paths

- **Decision**: Git always writes `/` in diff paths, so on a system whose separator is `\` replace `/` with `\`; elsewhere leave the path unchanged. Branch on `os.sep` so tests can simulate both systems with `monkeypatch`.
- **Rationale**: Matches the spec assumption that a backslash inside a diff path is a file-name character on POSIX and must not be converted. Normalization happens before de-duplication so equivalent spellings collapse (FR-004).
- **Alternatives**: `pathlib.PurePath(...)` (collapses `.` segments and trailing separators, changes spelling beyond delimiters); `os.path.normpath` (same problem, resolves `..`).

## R3. Logger initialisation and import order

- **Decision**: In `paths.py`, `_LOGGER = setup_logger(__name__, conf_dir=CONF_DIR)` with `from . import CONF_DIR`. In `__init__.py` move the `.paths` import below the bootstrap block so `CONF_DIR` exists when `paths` is imported (add a Pylint `wrong-import-position` disable for that line).
- **Rationale**: Constitution IV mandates this exact call and the `CONF_DIR` source. Today `__init__` imports `.paths` first, which would hit a partially initialised package.
- **Alternatives**: Import `CONF_DIR` lazily inside the function (repeated cost, hides dependency); build `CONF_DIR` in a separate module (changes the constitution-fixed source of `CONF_DIR`).

## R4. Normalizing `base_dir`

- **Decision**: Treat `/` and `\` both as delimiters in `base_dir` on every system (user clarification). Replace each with `os.sep`, collapse runs of delimiters into one, strip trailing delimiters, then join with exactly one `os.sep`. Empty or `None` means no prefix. A leading double delimiter is preserved when `os.sep` is `\` so Windows UNC prefixes (`\\server\share`) survive.
- **Rationale**: Satisfies FR-002/FR-003 and the edge cases (mixed, repeated, trailing delimiters; relative bases kept relative). A root base such as `/` or `C:\` still joins correctly because the stripped base is empty or `C:` before the single separator is added. `Path` inputs are converted with `str()` first.
- **Alternatives**: `PurePath` normalization (collapses `.`, platform-dependent parsing of the foreign delimiter, so not delimiter agnostic).

## R5. Debug logging content

- **Decision**: `logger.debug` with lazy `%s` arguments for: diff file read, normalized base directory (or none), each collected path with its change type, and per-type totals. Invalid-file conditions are logged with `logger.error` immediately before the existing exception is raised.
- **Rationale**: Meets FR-008/FR-009; lazy formatting keeps disabled-debug cost negligible; no change to results or exceptions (FR-010). `diffpaths/logging.ini` is protected and its root level is `INFO`, so debug lines appear only when the user's bootstrapped copy of the config lowers the level; documented in the quickstart rather than changing the file.
- **Alternatives**: Editing `logging.ini` to enable `DEBUG` (protected file, noisy console); `print` (not project convention).

## R6. Result typing

- **Decision**: Return type becomes `dict[ChangeType, list[str]]`, built in enum definition order (`ADDED`, `MODIFIED`, `DELETED`).
- **Rationale**: Keeps the three keys always present (FR-006) and iteration order identical to today.

## R7. Versioning

- **Decision**: No version change: 1.0.0 is not yet released, so this work ships as part of 1.0.0. New modules use `Since: 1.0.0`, and the changes are added to the existing `1.0.0` section of `CHANGELOG.md`.
- **Rationale**: Constitution VII requires `pyproject.toml`, `__init__.py`, the README badge and the changelog to change together on a version change; none is needed here. Constitution VI requires `Since` on new modules, which is the current version. The Windows separator change is not a breaking change for any released version.
