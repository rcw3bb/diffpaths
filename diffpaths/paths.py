"""Extracts changed file paths from a Git diff file.

Author: Ron Webb
Since: 1.0.0
"""

import re
from dataclasses import dataclass
from pathlib import Path

ADDED = "added"
MODIFIED = "modified"
DELETED = "deleted"

_DIFF_HEADER = "diff --git "
_DEV_NULL = "/dev/null"
_HUNK_END_MARKERS = ("@@", "Binary files ", "GIT binary patch")
_ESCAPES = {
    "a": 7,
    "b": 8,
    "t": 9,
    "n": 10,
    "v": 11,
    "f": 12,
    "r": 13,
    '"': 34,
    "\\": 92,
}
_ESCAPE_PATTERN = re.compile(rb"\\([0-7]{3}|.)", re.DOTALL)


@dataclass
class _FileEntry:
    """Header information collected for one file-level entry of a Git diff."""

    header: str
    kind: str = MODIFIED
    old_path: str | None = None
    new_path: str | None = None
    rename_from: str | None = None
    rename_to: str | None = None


def _unescape(match: re.Match[bytes]) -> bytes:
    """Decode one backslash escape of a Git quoted path."""
    token = match.group(1)
    if len(token) == 3 and token.isdigit():
        return bytes([int(token, 8)])
    return bytes([_ESCAPES.get(token.decode("ascii", "replace"), token[0])])


def _unquote(name: str) -> str:
    """Decode a Git C-style quoted path; unquoted names are returned unchanged."""
    if len(name) < 2 or not (name.startswith('"') and name.endswith('"')):
        return name
    raw = _ESCAPE_PATTERN.sub(_unescape, name[1:-1].encode("utf-8"))
    return raw.decode("utf-8", errors="replace")


def _strip_marker(name: str) -> str:
    """Remove the leading Git ``a/`` or ``b/`` marker from a path."""
    return name[2:] if name[:2] in ("a/", "b/") else name


def _marker_path(raw: str) -> str | None:
    """Return the path of a ---/+++ line value, or None for /dev/null."""
    name = _unquote(raw.split("\t", maxsplit=1)[0])
    return None if name == _DEV_NULL else _strip_marker(name)


def _split_header(header: str) -> str | None:
    """Return the new path from a ``diff --git`` header, or None when ambiguous."""
    if header.startswith('"'):
        end = re.match(r'"(?:[^"\\]|\\.)*"', header)
        rest = header[end.end() :].lstrip(" ") if end else ""
        return _strip_marker(_unquote(rest)) if rest else None
    half, remainder = divmod(len(header) - 5, 2)
    path = header[2 : 2 + half]
    if remainder or header != f"a/{path} b/{path}":
        return None
    return path


def _apply_header_line(entry: _FileEntry, line: str) -> None:
    """Update an entry from one extended header line."""
    if line.startswith("new file mode"):
        entry.kind = ADDED
    elif line.startswith("deleted file mode"):
        entry.kind = DELETED
    elif line.startswith("rename from "):
        entry.rename_from = _unquote(line[len("rename from ") :])
    elif line.startswith("rename to "):
        entry.rename_to = _unquote(line[len("rename to ") :])
    elif line.startswith("--- "):
        entry.old_path = _marker_path(line[4:])
    elif line.startswith("+++ "):
        entry.new_path = _marker_path(line[4:])


def _parse_entries(lines: list[str]) -> list[_FileEntry]:
    """Collect the file-level entries of a diff, ignoring hunk content."""
    entries: list[_FileEntry] = []
    in_header = False
    for line in lines:
        if line.startswith(_DIFF_HEADER):
            entries.append(_FileEntry(header=line[len(_DIFF_HEADER) :]))
            in_header = True
        elif in_header:
            if line.startswith(_HUNK_END_MARKERS):
                in_header = False
            else:
                _apply_header_line(entries[-1], line)
    return entries


def _classify(entry: _FileEntry) -> list[tuple[str, str]]:
    """Return the (change type, path) pairs described by one entry."""
    if entry.rename_from is not None and entry.rename_to is not None:
        return [(DELETED, entry.rename_from), (ADDED, entry.rename_to)]
    if entry.kind == DELETED:
        path = entry.old_path or _split_header(entry.header)
    else:
        path = entry.new_path or _split_header(entry.header)
    return [(entry.kind, path)] if path else []


def _join_base_dir(base_dir: str, path: str) -> str:
    """Prefix a path with the base directory using exactly one separator."""
    return f"{base_dir.rstrip('/\\')}/{path}"


def _validate_diff_file(diff_file: Path) -> None:
    """Raise the documented error unless the path is an existing regular file."""
    if not diff_file.exists():
        raise FileNotFoundError(f"Diff file does not exist: {diff_file}")
    if diff_file.is_dir():
        raise IsADirectoryError(f"Diff file path is a directory: {diff_file}")
    if not diff_file.is_file():
        raise ValueError(f"Diff file path is not a regular file: {diff_file}")


def extract_changed_paths(
    diff_file_path: str | Path, base_dir: str | Path | None = None
) -> dict[str, list[str]]:
    """Extract the added, modified, and deleted paths from a Git diff file.

    Args:
        diff_file_path: Existing diff file, relative to the working directory or absolute.
        base_dir: Optional prefix joined to every returned path with a single separator.

    Returns:
        A dictionary with ``added``, ``modified`` and ``deleted`` keys, each mapped to the
        paths in first-seen order without duplicates. A rename is reported as the old path
        deleted and the new path added.

    Raises:
        TypeError: If ``diff_file_path`` is omitted.
        FileNotFoundError: If the path does not exist.
        IsADirectoryError: If the path is a directory.
        ValueError: If the path exists but is not a regular file.
    """
    diff_file = Path(diff_file_path)
    _validate_diff_file(diff_file)
    text = diff_file.read_text(encoding="utf-8", errors="replace")

    found: dict[str, dict[str, None]] = {ADDED: {}, MODIFIED: {}, DELETED: {}}
    for entry in _parse_entries(text.split("\n")):
        for change_type, path in _classify(entry):
            found[change_type][path] = None

    prefix = str(base_dir) if base_dir is not None else ""
    return {
        change_type: [
            _join_base_dir(prefix, path) if prefix else path for path in paths
        ]
        for change_type, paths in found.items()
    }
