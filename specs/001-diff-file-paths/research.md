# Research: Diff File Paths Extraction

## Decision: Use the Python standard library for parsing

- **Decision**: Read the supplied diff as UTF-8 while tolerating invalid UTF-8 bytes outside file-path headers, and classify paths from Git diff headers and file-level metadata; do not add a runtime parser dependency.
- **Rationale**: The supported input is explicitly standard Git unified diff, and the required output only needs file-level statuses and paths. Standard-library parsing keeps the package small and avoids dependency and installation changes.
- **Alternatives considered**:
  - Add a third-party diff parser: unnecessary for the specified input and output, and would add maintenance and dependency costs.
  - Invoke Git as a subprocess: adds an external executable requirement and is not appropriate for a portable library that reads an existing diff file.

## Decision: Represent the result as ordered path lists

- **Decision**: Return one dictionary with stable `added`, `modified`, and `deleted` keys, each mapped to an ordered list; suppress duplicate paths within a category.
- **Rationale**: This directly matches FR-003, FR-004, and FR-010 and preserves the order users see in the diff.
- **Alternatives considered**:
  - Sets: would discard ordering, contrary to FR-010.
  - Omit categories without matches: contrary to FR-004.

## Decision: Treat rename metadata as delete plus add

- **Decision**: A recognized rename contributes its old path to deleted and its new path to added.
- **Rationale**: This matches FR-009 and avoids introducing a fourth result category.
- **Alternatives considered**:
  - Add a separate renamed category: conflicts with the specified three-key result shape.
  - Report only the destination: loses the old path and conflicts with the clarification.

  ## Decision: Preserve diff paths without resolving them

  - **Decision**: Remove Git path markers but preserve the path spelling from the diff; do not resolve paths against the local filesystem.
  - **Rationale**: The result describes paths represented in the diff, and the input does not require the changed files to exist in the caller's current checkout.
  - **Alternatives considered**:
    - Return filesystem-resolved paths: could change the relative spelling or fail when the changed file is absent locally.

  ## Decision: Define distinct invalid-input exceptions

  - **Decision**: Use `TypeError` for an omitted required argument, `FileNotFoundError` for a nonexistent diff path, `IsADirectoryError` for a directory, and `ValueError` for any other existing non-regular path.
  - **Rationale**: These standard exception types distinguish caller omissions from path lookup and file-type failures without introducing a custom exception hierarchy.
  - **Alternatives considered**:
    - A single generic exception for all invalid inputs: makes failure cases less specific to callers.

  ## Decision: Make the performance target reproducible

  - **Decision**: Benchmark a deterministic 10,000-entry diff on the validation runner, record its OS, processor model/core count, available memory, and Python version, and report the median of five runs. Include file reading and processing in timed runs; exclude fixture generation and interpreter startup.
  - **Rationale**: Recording the machine and measurement boundaries makes results repeatable and comparable without relying on an unstated hardware baseline.
  - **Alternatives considered**:
    - Apply the same wall-time threshold to unspecified machines: hardware variability can make results incomparable.
    - Exclude file reading: would not measure the caller-visible operation described by the success criterion.

  ## Decision: Tolerate invalid UTF-8 outside file-path headers

  - **Decision**: Invalid UTF-8 bytes outside file-path headers must not prevent extraction of valid UTF-8 paths; path headers are assumed to use valid UTF-8.
  - **Rationale**: This meets the repository requirement to tolerate odd diff text bytes while keeping returned file paths clear and preserving an explicit encoding boundary.
  - **Alternatives considered**:
    - Reject any invalid UTF-8 byte in the diff: would fail on unrelated diff content even when file paths are readable.
    - Guess a decoding for invalid path-header bytes: could silently corrupt returned paths.

## Decision: Apply the optional base directory as a path prefix

- **Decision**: With a base directory, prefix each returned diff path with it while ensuring one separator at the join; without it, preserve the unprefixed diff path.
- **Rationale**: This follows FR-006 through FR-008 and does not require checking whether target files exist.
- **Alternatives considered**:
  - Resolve paths against the filesystem: could change spelling or discard the prefix for absolute paths, and is outside the stated behavior.
  - Require the base directory to exist: unsupported by the requirements and would constrain callers unnecessarily.

## Decision: Raise explicit errors for invalid input paths

- **Decision**: Reject missing/non-file paths rather than returning an empty result; use standard exceptions with messages identifying the input problem.
- **Rationale**: Makes failure distinguishable from a valid empty diff as required by FR-011 and SC-005.
- **Alternatives considered**:
  - Return empty category lists for invalid input: indistinguishable from a valid empty diff.
  - Add a custom exception hierarchy: unnecessary for the small public API.
