# Quickstart: Diff File Paths Extraction

## Prerequisites

- Python 3.14+
- Poetry and the project's installed dependencies
- A Git unified diff file containing representative additions, modifications, and deletions

## Validate the library behavior

After implementation, call the public function using a relative or absolute diff path. Check that the returned dictionary has exactly `added`, `modified`, and `deleted` keys and that each list contains the expected file paths.

Run these focused scenarios:

1. A diff containing one added, one modified, and one deleted path.
2. Relative and absolute input diff paths.
3. Optional `base_dir` prefix, both with and without a trailing separator.
4. Rename metadata, binary changes, and mode-only changes.
5. Duplicate hunks, spaces and non-ASCII path names, LF/CRLF input, and invalid UTF-8 bytes outside file-path headers.
6. Empty or unrecognized diff, which yields all three empty lists.
7. Omitted path (`TypeError`), nonexistent path (`FileNotFoundError`), directory path (`IsADirectoryError`), and another existing non-regular path (`ValueError`), each identifying the invalid input and returning no result.
8. A deterministic diff with 10,000 changed-file entries. Generate the fixture before timing; time five calls including file reading and processing but excluding fixture generation and interpreter startup. Report the median elapsed time and record the validation runner's operating system, processor model and core count, available memory, and Python version. The median must be under 5 seconds.

## Run repository checks

```powershell
poetry run pytest --cov=diffpaths tests --cov-report html
poetry run black diffpaths
poetry run pylint diffpaths
```

The tests must pass, coverage must remain at or above 80%, Black must report no formatting changes, and Pylint must score 10/10.

See [the API contract](./contracts/library-api.md) and [the data model](./data-model.md) for the returned shape and error behavior.

## Validation Record

The 10,000-entry benchmark was run on December 24, 2026 with these runner details:

- Operating system: Windows 11 10.0.26300
- Processor: Intel64 Family 6 Model 141 Stepping 1, GenuineIntel, 16 logical cores
- Available memory: 12.1 GiB
- Python: 3.14.4
- Run type: five calls including diff-file reading and processing, excluding fixture generation and interpreter startup

Five run times: 0.0374 seconds, 0.0336 seconds, 0.0334 seconds, 0.0361 seconds, and 0.0343 seconds.
Median: 0.0343 seconds.
