# Library API Contract

Extends the [001 contract](../../001-diff-file-paths/contracts/library-api.md); everything not stated here is unchanged.

## Public surface

```python
from diffpaths import ChangeType, extract_changed_paths

extract_changed_paths(diff_file_path, base_dir=None) -> dict[ChangeType, list[str]]
```

- `ChangeType`: enumeration with exactly `ADDED` (`"added"`), `MODIFIED` (`"modified"`), `DELETED` (`"deleted"`); importable from `diffpaths`.
- The result is keyed by `ChangeType` members. Because members equal their text, `result["added"]` and `result[ChangeType.ADDED]` return the same list.

## Path rules

- Every returned path (all categories, both sides of a rename) uses the operating system's separator (`os.sep`): `src\pkg\a.txt` on Windows, `src/pkg/a.txt` on POSIX.
- `base_dir` accepts `/`, `\`, or a mix on any system and is normalized to `os.sep` when used; repeated and trailing delimiters collapse so exactly one separator joins `base_dir` and each path.
- Only delimiters change: no resolution, no `.`/`..` collapsing, no filesystem checks. On POSIX a backslash inside a diff path is a file-name character and is kept.
- Lists keep first-seen order and contain no duplicates after normalization.

## Logging

- Logger name `diffpaths.paths`, configured through the package's `CONF_DIR` logging setup.
- DEBUG: diff file read, base directory applied, each path with its change type, totals per change type.
- ERROR: logged before raising for a missing, directory, or non-regular diff path.
- Logging never alters results or exceptions.

## Errors

Unchanged: `TypeError`, `FileNotFoundError`, `IsADirectoryError`, `ValueError` as in the 001 contract.

## Compatibility

Text-keyed lookups keep working. Returned paths use the operating system's separator, so on Windows they contain backslashes.
