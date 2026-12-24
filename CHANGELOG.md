# Changelog

## 1.0.0 - 2026-12-23

### Added

- Initial project scaffold for extracting the added, modified, and deleted file paths from a Git diff file.
- `extract_changed_paths` returns the added, modified, and deleted paths of a Git diff file, with optional base-directory prefixing.
- Returned paths and the optional `base_dir` use the directory/file separator of the operating system; `base_dir` accepts forward slashes, backslashes, or a mix.
- `ChangeType` enumeration (`ADDED`, `MODIFIED`, `DELETED`) is exposed from the package and keys the result; the plain texts `added`, `modified`, and `deleted` still work as keys.
- Debug logging of the diff file, base directory, collected paths, and totals, plus error logging for invalid diff file paths.
