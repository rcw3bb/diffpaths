# Library API Contract

## Operation

Extract changed file paths from a Git diff file.

## Call shape

Provide `extract_changed_paths` from the `diffpaths` package:

```python
extract_changed_paths(diff_file_path, base_dir=None)
```

- `diff_file_path`: required `str` or `pathlib.Path` naming an existing diff file.
- `base_dir`: optional `str` or `pathlib.Path`; when supplied, it prefixes each returned path with one separator at the join.
- Return value: `dict[str, list[str]]` with exactly `added`, `modified`, and `deleted` keys.
- Each list preserves first-seen diff order and contains no duplicate path.
- Paths preserve the relative spelling in the diff, without Git's `a/`, `b/`, and `/dev/null` markers and without filesystem resolution.
- A rename is represented by the old path in `deleted` and new path in `added`.

## Errors

- Omitting `diff_file_path` raises `TypeError` identifying the missing argument.
- A nonexistent path raises `FileNotFoundError`; a directory path raises `IsADirectoryError`; any other existing non-regular path raises `ValueError`. Each path error identifies the supplied path and none returns a result.
- A valid empty or unrecognized diff yields all three keys with empty lists.
- Invalid UTF-8 bytes outside file-path headers do not prevent extraction; file-path headers are assumed to use valid UTF-8.

## Stability

The function is library-only. This feature does not define a command-line interface, stdout format, or external service contract.
