# intent.md

## Requested by
Ron Webb, Developer, 2026/12/24

## What they said
In the current workspace, an app that accepts a mandatory positional parameter accepting a diff file that can be relative or absolute path. From the diff file, return all the added, modified, and deleted files as dictionary where the values are the files. If an optional --base-dir was provided the collected files must be prefixed with it.

## What problem this solves
There is no way to take a diff file and get the files it adds, modifies, and deletes, grouped by change type, with an optional base directory prepended to each path.

## Why now
A new project.

## Constraints already known
A library.

## Explicitly out of scope
Not specified by the requester.
