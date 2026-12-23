# Data Model: Diff File Paths Extraction

## Diff File

A caller-supplied path to a text file containing a standard Git unified diff.

**Input attributes**

- `path`: Required file path; may be relative to the current working directory or absolute.
- `base_directory`: Optional path prefix supplied by the caller.
- `contents`: Standard Git unified diff text. Invalid UTF-8 bytes may occur outside file-path headers; file-path headers use valid UTF-8.

**Validation**

- The diff path must identify an existing regular file.
- A missing required argument raises `TypeError`; a nonexistent path raises `FileNotFoundError`; a directory path raises `IsADirectoryError`; any other existing non-regular path raises `ValueError`. Each identifies the input problem and none returns a result.
- Handle LF and CRLF line endings consistently. Invalid UTF-8 bytes outside file-path headers must not prevent valid path extraction.

## Changed File

A path identified by a file-level entry in the diff.

**Attributes**

- `path`: The relative file path as written in the diff, without markers such as `a/`, `b/`, or `/dev/null`, and without filesystem resolution.
- `change_type`: Exactly one of `added`, `modified`, or `deleted`, subject to rename behavior below.
- `position`: Order of first appearance in the diff, used to retain stable output order.

**Classification**

- New files map to `added`; removed files map to `deleted`; other changed files map to `modified`.
- A rename maps the old path to `deleted` and the new path to `added`.
- Mode-only and binary file changes are included in the applicable category.
- Each path occurs no more than once in a category.

## Change Result

A dictionary with exactly three keys:

- `added`: ordered list of added paths.
- `modified`: ordered list of modified paths.
- `deleted`: ordered list of deleted paths.

All keys are present even when their lists are empty. If a base directory is supplied, each value path is prefixed with it using exactly one separator at the join; otherwise paths remain unprefixed. No relationship to on-disk changed files is required.
