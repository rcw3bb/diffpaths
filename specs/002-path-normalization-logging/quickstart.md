# Quickstart: Path Normalization, Logging, and Change-Type Enum

## Prerequisites

- Python 3.14+ and Poetry; run `poetry install`
- A Git diff file that adds `src/pkg/a.txt`, modifies `src/b.txt`, and deletes `c.txt`

## Validate behavior

See [library-api.md](./contracts/library-api.md) and [data-model.md](./data-model.md) for the rules being checked.

1. **OS delimiter**: call `extract_changed_paths` on the diff; every path uses `os.sep` (backslashes on Windows, forward slashes on POSIX), including both sides of a rename.
2. **Base directory**: call with `base_dir` as `C:\work/repo`, `work\repo`, `work//repo/`, and a `Path`; each result begins with the base normalized to `os.sep` followed by exactly one separator. Relative bases stay relative.
3. **Enum**: `from diffpaths import ChangeType`; confirm it has only `ADDED`, `MODIFIED`, `DELETED`, that `result[ChangeType.ADDED]` equals `result["added"]`, and that an empty diff still yields all three keys.
4. **Logging**: with the root level of the bootstrapped `logging.ini` (found under `DIFFPATHS_CONFIG_DIR`, shown by `diffpaths.CONF_DIR`) lowered to `DEBUG`, process the diff and read `diffpaths.log`; it lists the diff file, base directory, each path with its change type, and the totals. Process a missing file and confirm the ERROR entry plus the unchanged `FileNotFoundError`.
5. **Neutrality**: results are identical with debug logging on and off.

Automated tests simulate both separators by patching `os.sep`, so they run on any platform.

## Run repository checks

```powershell
poetry run black diffpaths tests
poetry run pylint diffpaths
poetry run pytest --cov=diffpaths tests --cov-report html
```

Expected: Pylint 10/10, all tests passing, coverage at or above 80%.
