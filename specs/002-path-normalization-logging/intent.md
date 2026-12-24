# intent.md

## Requested by
Ron Webb, Developer, December 24, 2026

## What they said
> Create in the current workspace.
> - Add logging to help on debugging.
> - The file collected must be normalized to have the directory/file delimiter based on OS.
> - The optional base_dir must also be normalized to have the delimiter based on OS.
> - The ADDED, MODIFIED, and DELETED must be an enum and exposed.

## What problem this solves
Collected file paths and the optional base_dir do not use the directory/file delimiter of the operating system, there is not enough logging to help with debugging, and the ADDED, MODIFIED, and DELETED categories are not available as an exposed enum.

## Why now
Enhancement after testing.

## Constraints already known
Not specified by the requester.

## Explicitly out of scope
Not specified by the requester.
