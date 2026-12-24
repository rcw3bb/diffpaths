# Data Model: Path Normalization, Logging, and Change-Type Enum

## ChangeType

String-valued enumeration naming a change category.

| Member | Value |
|--------|-------|
| `ADDED` | `"added"` |
| `MODIFIED` | `"modified"` |
| `DELETED` | `"deleted"` |

Rules: exactly these three members; each equals and hashes like its text value so text lookups remain valid.

## Result

`dict[ChangeType, list[str]]`

- Always contains all three keys, in the order `ADDED`, `MODIFIED`, `DELETED`.
- Each list holds collected paths in first-seen order with no duplicates after normalization.

## Collected Path

A path taken from the diff (renames contribute the old path to `DELETED` and the new path to `ADDED`).

- Git's `a/`/`b/` markers, quoting, and `/dev/null` handling are unchanged.
- Normalization: delimiters become the operating system's separator; nothing else changes.
- With a base directory: `<normalized base><separator><normalized path>`.

## Base Directory

Optional `str` or `Path`; delimiter agnostic.

- Both `/` and `\` are delimiters on any system.
- Repeated delimiters collapse to one; trailing delimiters are removed before joining; a leading double delimiter is kept on Windows (UNC).
- Empty or `None` means no prefix; relative values stay relative.
