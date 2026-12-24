"""Tests for the changed file path extraction.

Author: Ron Webb
Since: 1.0.0
"""

import logging
import os
from pathlib import Path

import pytest

import diffpaths
from diffpaths import ChangeType, extract_changed_paths

EMPTY = {"added": [], "modified": [], "deleted": []}


def _os(path: str) -> str:
    """Return the forward-slash path written with the running operating system separator."""
    return path.replace("/", os.sep)


def _write(tmp_path: Path, content: str | bytes, name: str = "change.diff") -> Path:
    """Write diff content to a file without newline translation and return its path."""
    path = tmp_path / name
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path


def _modify(path: str) -> str:
    """Build a standard Git diff entry that modifies the given path."""
    return (
        f"diff --git a/{path} b/{path}\n"
        "index 1111111..2222222 100644\n"
        f"--- a/{path}\n"
        f"+++ b/{path}\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n"
    )


def _add(path: str) -> str:
    """Build a standard Git diff entry that adds the given path."""
    return (
        f"diff --git a/{path} b/{path}\n"
        "new file mode 100644\n"
        "index 0000000..2222222\n"
        "--- /dev/null\n"
        f"+++ b/{path}\n"
        "@@ -0,0 +1 @@\n"
        "+new\n"
    )


def _delete(path: str) -> str:
    """Build a standard Git diff entry that deletes the given path."""
    return (
        f"diff --git a/{path} b/{path}\n"
        "deleted file mode 100644\n"
        "index 1111111..0000000\n"
        f"--- a/{path}\n"
        "+++ /dev/null\n"
        "@@ -1 +0,0 @@\n"
        "-old\n"
    )


def test_classifies_added_modified_and_deleted(tmp_path: Path) -> None:
    """Each file is reported once under its change type without Git markers."""
    diff = _write(tmp_path, _add("a.txt") + _modify("b.txt") + _delete("c.txt"))

    assert extract_changed_paths(diff) == {
        "added": ["a.txt"],
        "modified": ["b.txt"],
        "deleted": ["c.txt"],
    }


def test_package_exports_function() -> None:
    """The function is exposed from the package root."""
    assert diffpaths.extract_changed_paths is extract_changed_paths


def test_result_always_contains_all_keys(tmp_path: Path) -> None:
    """Categories without matches are present with empty lists."""
    diff = _write(tmp_path, _add("only.txt"))

    assert extract_changed_paths(diff) == {
        "added": ["only.txt"],
        "modified": [],
        "deleted": [],
    }


@pytest.mark.parametrize(
    "content", ["", "just some text\nnot a diff\n", "--- a/x\n+++ b/x\n@@ -1 +1 @@\n"]
)
def test_empty_or_unrecognized_diff_yields_empty_lists(
    tmp_path: Path, content: str
) -> None:
    """A valid but empty or unrecognized diff is not an error."""
    assert extract_changed_paths(_write(tmp_path, content)) == EMPTY


def test_accepts_relative_and_absolute_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Relative paths resolve against the working directory and match absolute ones."""
    diff = _write(tmp_path, _modify("b.txt"))
    monkeypatch.chdir(tmp_path)

    expected = {"added": [], "modified": ["b.txt"], "deleted": []}
    assert extract_changed_paths(diff.name) == expected
    assert extract_changed_paths(os.fspath(diff)) == expected
    assert extract_changed_paths(diff) == expected


def test_duplicate_hunks_and_entries_are_reported_once(tmp_path: Path) -> None:
    """Repeated hunks and repeated entries for a path do not duplicate it."""
    extra_hunk = "@@ -10 +10 @@\n-x\n+y\n"
    diff = _write(
        tmp_path, _modify("a.txt") + extra_hunk + _modify("b.txt") + _modify("a.txt")
    )

    assert extract_changed_paths(diff)["modified"] == ["a.txt", "b.txt"]


def test_order_follows_first_appearance(tmp_path: Path) -> None:
    """Paths keep the order in which they first appear in the diff."""
    diff = _write(tmp_path, _modify("z.txt") + _modify("a.txt") + _modify("m.txt"))

    assert extract_changed_paths(diff)["modified"] == ["z.txt", "a.txt", "m.txt"]


def test_rename_is_deleted_old_and_added_new(tmp_path: Path) -> None:
    """A rename reports the old path as deleted and the new path as added."""
    diff = _write(
        tmp_path,
        "diff --git a/old name.txt b/new name.txt\n"
        "similarity index 90%\n"
        "rename from old name.txt\n"
        "rename to new name.txt\n"
        "index 1111111..2222222 100644\n"
        "--- a/old name.txt\t\n"
        "+++ b/new name.txt\t\n"
        "@@ -1 +1 @@\n"
        "-a\n"
        "+b\n",
    )

    assert extract_changed_paths(diff) == {
        "added": ["new name.txt"],
        "modified": [],
        "deleted": ["old name.txt"],
    }


def test_pure_rename_without_content_change(tmp_path: Path) -> None:
    """A 100% similarity rename has no ---/+++ lines but is still reported."""
    diff = _write(
        tmp_path,
        "diff --git a/src/old.py b/lib/new.py\n"
        "similarity index 100%\n"
        "rename from src/old.py\n"
        "rename to lib/new.py\n",
    )

    assert extract_changed_paths(diff) == {
        "added": [_os("lib/new.py")],
        "modified": [],
        "deleted": [_os("src/old.py")],
    }


def test_mode_only_change_is_modified(tmp_path: Path) -> None:
    """A mode-only change has no content headers and is reported as modified."""
    diff = _write(
        tmp_path,
        "diff --git a/run.sh b/run.sh\nold mode 100644\nnew mode 100755\n",
    )

    assert extract_changed_paths(diff)["modified"] == ["run.sh"]


def test_binary_changes_are_classified(tmp_path: Path) -> None:
    """Binary additions, modifications and deletions are classified like text."""
    diff = _write(
        tmp_path,
        "diff --git a/new.png b/new.png\n"
        "new file mode 100644\n"
        "index 0000000..2222222\n"
        "Binary files /dev/null and b/new.png differ\n"
        "diff --git a/mod.png b/mod.png\n"
        "index 1111111..2222222 100644\n"
        "Binary files a/mod.png and b/mod.png differ\n"
        "diff --git a/gone.png b/gone.png\n"
        "deleted file mode 100644\n"
        "index 1111111..0000000\n"
        "GIT binary patch\n"
        "literal 0\n"
        "HcmV?d00001\n",
    )

    assert extract_changed_paths(diff) == {
        "added": ["new.png"],
        "modified": ["mod.png"],
        "deleted": ["gone.png"],
    }


def test_empty_new_file_and_empty_deleted_file(tmp_path: Path) -> None:
    """Entries without ---/+++ lines use the diff header for the path."""
    diff = _write(
        tmp_path,
        "diff --git a/empty.txt b/empty.txt\n"
        "new file mode 100644\n"
        "index 0000000..e69de29\n"
        "diff --git a/dir with space/gone.txt b/dir with space/gone.txt\n"
        "deleted file mode 100644\n"
        "index e69de29..0000000\n",
    )

    assert extract_changed_paths(diff) == {
        "added": ["empty.txt"],
        "modified": [],
        "deleted": [_os("dir with space/gone.txt")],
    }


def test_paths_with_spaces_and_non_ascii_are_intact(tmp_path: Path) -> None:
    """Spaces and non-ASCII characters are preserved, including quoted Git names."""
    diff = _write(
        tmp_path,
        _modify("my dir/my file.txt")
        + _add("naïve/日本語.txt")
        + 'diff --git "a/caf\\303\\251.txt" "b/caf\\303\\251.txt"\n'
        "index 1111111..2222222 100644\n"
        '--- "a/caf\\303\\251.txt"\n'
        '+++ "b/caf\\303\\251.txt"\n'
        "@@ -1 +1 @@\n"
        "-a\n"
        "+b\n",
    )

    result = extract_changed_paths(diff)

    assert result["modified"] == [_os("my dir/my file.txt"), "café.txt"]
    assert result["added"] == [_os("naïve/日本語.txt")]


def test_path_markers_are_removed_without_filesystem_resolution(
    tmp_path: Path,
) -> None:
    """Only the leading Git marker is removed and the spelling is preserved."""
    diff = _write(
        tmp_path,
        _modify("a/a/deep.txt") + _modify("../up/./x.txt") + _modify("b/b.txt"),
    )

    assert extract_changed_paths(diff)["modified"] == [
        _os("a/a/deep.txt"),
        _os("../up/./x.txt"),
        _os("b/b.txt"),
    ]


def test_crlf_and_lf_are_equivalent(tmp_path: Path) -> None:
    """Windows and Unix line endings produce identical results."""
    content = _add("a.txt") + _modify("b.txt") + _delete("c.txt")
    lf = _write(tmp_path, content, "lf.diff")
    crlf = _write(tmp_path, content.replace("\n", "\r\n"), "crlf.diff")

    assert extract_changed_paths(crlf) == extract_changed_paths(lf)
    assert extract_changed_paths(crlf)["added"] == ["a.txt"]


def test_invalid_utf8_outside_path_headers_is_tolerated(tmp_path: Path) -> None:
    """Invalid bytes in hunk content do not prevent path extraction."""
    content = _modify("a.txt").encode("utf-8") + b"+bad \xff\xfe bytes\n"
    content += _add("b.txt").encode("utf-8")

    assert extract_changed_paths(_write(tmp_path, content)) == {
        "added": ["b.txt"],
        "modified": ["a.txt"],
        "deleted": [],
    }


def test_hunk_content_that_looks_like_headers_is_ignored(tmp_path: Path) -> None:
    """Added or removed lines resembling headers are not treated as entries."""
    diff = _write(
        tmp_path,
        "diff --git a/doc.diff b/doc.diff\n"
        "index 1111111..2222222 100644\n"
        "--- a/doc.diff\n"
        "+++ b/doc.diff\n"
        "@@ -1,3 +1,3 @@\n"
        "--- a/fake.txt\n"
        "+++ b/fake.txt\n"
        "-new file mode 100644\n"
        "+rename to nowhere.txt\n",
    )

    assert extract_changed_paths(diff) == {
        "added": [],
        "modified": ["doc.diff"],
        "deleted": [],
    }


def test_quoted_header_without_content_lines_and_escapes(tmp_path: Path) -> None:
    """Quoted Git names with escapes are decoded when only the header names the file."""
    diff = _write(
        tmp_path,
        'diff --git "a/caf\\303\\251 \\"q\\"\\t\\\\.sh" "b/caf\\303\\251 \\"q\\"\\t\\\\.sh"\n'
        "old mode 100644\n"
        "new mode 100755\n"
        'diff --git "a/x" y\n'
        "old mode 100644\n"
        "new mode 100755\n",
    )

    assert extract_changed_paths(diff)["modified"] == ['café "q"\t\\.sh', "y"]


def test_ambiguous_header_without_other_path_information_is_skipped(
    tmp_path: Path,
) -> None:
    """An entry whose path cannot be determined is not reported."""
    diff = _write(
        tmp_path,
        "diff --git a/one b/two\nold mode 100644\nnew mode 100755\n"
        'diff --git "a/only"\nold mode 100644\nnew mode 100755\n',
    )

    assert extract_changed_paths(diff) == EMPTY


def test_copy_metadata_is_outside_requested_categories(tmp_path: Path) -> None:
    """Copy metadata is outside the three requested change categories."""
    diff = _write(
        tmp_path,
        "diff --git a/src.txt b/dst.txt\n"
        "similarity index 100%\n"
        "copy from src.txt\n"
        "copy to dst.txt\n",
    )

    assert extract_changed_paths(diff) == EMPTY


def test_timestamp_suffix_is_removed_from_unified_headers(tmp_path: Path) -> None:
    """Unified-diff timestamps do not become part of modified paths."""
    diff = _write(
        tmp_path,
        "diff --git a/a.txt b/a.txt\n"
        "index 1111111..2222222 100644\n"
        "--- a/a.txt\t2026-12-24 01:00:00 +1300\n"
        "+++ b/a.txt\t2026-12-24 01:00:00 +1300\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
    )

    assert extract_changed_paths(diff) == {
        "added": [],
        "modified": ["a.txt"],
        "deleted": [],
    }


def test_base_dir_prefixes_every_category(tmp_path: Path) -> None:
    """A supplied base directory prefixes added, modified and deleted paths."""
    diff = _write(tmp_path, _add("a.txt") + _modify("src/b.txt") + _delete("c.txt"))

    assert extract_changed_paths(diff, base_dir="/repo") == {
        "added": [_os("/repo/a.txt")],
        "modified": [_os("/repo/src/b.txt")],
        "deleted": [_os("/repo/c.txt")],
    }


def test_paths_are_unprefixed_when_base_dir_is_omitted(tmp_path: Path) -> None:
    """Without a base directory paths are reported as written in the diff."""
    diff = _write(tmp_path, _modify("src/b.txt"))

    assert extract_changed_paths(diff, None) == extract_changed_paths(diff)
    assert extract_changed_paths(diff)["modified"] == [_os("src/b.txt")]


@pytest.mark.parametrize("base_dir", ["/repo", "/repo/", "/repo//", "/repo\\"])
def test_base_dir_trailing_separator_is_irrelevant(
    tmp_path: Path, base_dir: str
) -> None:
    """The join uses exactly one separator regardless of trailing separators."""
    diff = _write(tmp_path, _modify("src/b.txt"))

    assert extract_changed_paths(diff, base_dir=base_dir)["modified"] == [
        _os("/repo/src/b.txt")
    ]


def test_base_dir_accepts_path_objects(tmp_path: Path) -> None:
    """A Path base directory is prefixed like a string."""
    diff = _write(tmp_path, _modify("b.txt"))

    result = extract_changed_paths(diff, base_dir=tmp_path / "repo")

    assert result["modified"] == [f"{tmp_path / 'repo'}{os.sep}b.txt"]


def test_root_base_dir_keeps_single_separator(tmp_path: Path) -> None:
    """A base directory consisting only of a separator does not double it."""
    diff = _write(tmp_path, _modify("b.txt"))

    assert extract_changed_paths(diff, base_dir="/")["modified"] == [_os("/b.txt")]


def test_missing_required_argument_raises_type_error() -> None:
    """Omitting the diff path raises TypeError naming the argument."""
    with pytest.raises(TypeError, match="diff_file_path"):
        extract_changed_paths()  # type: ignore[call-arg]  # pylint: disable=no-value-for-parameter


def test_nonexistent_path_raises_file_not_found(tmp_path: Path) -> None:
    """A nonexistent diff path raises FileNotFoundError identifying the path."""
    missing = tmp_path / "missing.diff"

    with pytest.raises(FileNotFoundError, match="missing.diff"):
        extract_changed_paths(missing)


def test_directory_path_raises_is_a_directory(tmp_path: Path) -> None:
    """A directory path raises IsADirectoryError identifying the path."""
    with pytest.raises(IsADirectoryError, match=tmp_path.name):
        extract_changed_paths(tmp_path)


def test_other_non_regular_path_raises_value_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An existing path that is neither file nor directory raises ValueError."""
    special = _write(tmp_path, "", "special")
    monkeypatch.setattr(Path, "is_file", lambda self: False)
    monkeypatch.setattr(Path, "is_dir", lambda self: False)

    with pytest.raises(ValueError, match="special"):
        extract_changed_paths(special)


_RENAME = (
    "diff --git a/old/x.py b/new/y.py\n"
    "similarity index 100%\n"
    "rename from old/x.py\n"
    "rename to new/y.py\n"
)


@pytest.mark.parametrize("separator", ["\\", "/"])
def test_paths_use_operating_system_separator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, separator: str
) -> None:
    """Every category, including both sides of a rename, uses the system separator."""
    diff = _write(
        tmp_path,
        _add("src/pkg/a.txt") + _modify("src/b.txt") + _delete("lib/c.txt") + _RENAME,
    )
    monkeypatch.setattr(os, "sep", separator)

    assert extract_changed_paths(diff) == {
        "added": [f"src{separator}pkg{separator}a.txt", f"new{separator}y.py"],
        "modified": [f"src{separator}b.txt"],
        "deleted": [f"lib{separator}c.txt", f"old{separator}x.py"],
    }


def test_git_quoted_path_is_normalized_after_decoding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A quoted Git name is decoded first and then given the system separator."""
    diff = _write(
        tmp_path,
        'diff --git "a/dir/caf\\303\\251.txt" "b/dir/caf\\303\\251.txt"\n'
        "old mode 100644\n"
        "new mode 100755\n",
    )
    monkeypatch.setattr(os, "sep", "\\")

    assert extract_changed_paths(diff)["modified"] == ["dir\\café.txt"]


def test_backslash_in_diff_path_is_a_file_name_character_on_forward_slash_systems(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without a backslash separator a diff path keeps its backslash untouched."""
    diff = _write(
        tmp_path,
        'diff --git "a/dir/we\\\\ird.txt" "b/dir/we\\\\ird.txt"\n'
        "old mode 100644\n"
        "new mode 100755\n",
    )
    monkeypatch.setattr(os, "sep", "/")

    assert extract_changed_paths(diff)["modified"] == ["dir/we\\ird.txt"]


def test_paths_differing_only_by_delimiter_are_reported_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Entries that normalize to the same path are de-duplicated in first-seen order."""
    diff = _write(
        tmp_path,
        _modify("dir/x.txt") + 'diff --git "a/dir\\\\x.txt" "b/dir\\\\x.txt"\n'
        "old mode 100644\n"
        "new mode 100755\n" + _modify("other.txt"),
    )
    monkeypatch.setattr(os, "sep", "\\")

    assert extract_changed_paths(diff)["modified"] == ["dir\\x.txt", "other.txt"]


@pytest.mark.parametrize(
    ("separator", "base_dir", "expected_base"),
    [
        ("/", "C:\\work/repo", "C:/work/repo"),
        ("\\", "C:\\work/repo", "C:\\work\\repo"),
        ("/", "work\\repo", "work/repo"),
        ("/", "work//repo", "work/repo"),
        ("\\", "work//repo\\\\", "work\\repo"),
        ("/", "..\\repo", "../repo"),
        ("\\", ".", "."),
        ("/", "/", ""),
        ("\\", "C:\\", "C:"),
        ("\\", "//server/share", "\\\\server\\share"),
        ("\\", "\\\\server\\share\\", "\\\\server\\share"),
        ("/", "//server/share", "/server/share"),
    ],
)
def test_base_dir_is_delimiter_agnostic_and_normalized(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    separator: str,
    base_dir: str,
    expected_base: str,
) -> None:
    """Any delimiter mix in the base directory becomes single system separators."""
    diff = _write(tmp_path, _modify("b.txt"))
    monkeypatch.setattr(os, "sep", separator)

    assert extract_changed_paths(diff, base_dir=base_dir)["modified"] == [
        f"{expected_base}{separator}b.txt"
    ]


@pytest.mark.parametrize("base_dir", ["", None])
def test_empty_base_dir_means_no_prefix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, base_dir: str | None
) -> None:
    """An empty or omitted base directory leaves the paths unprefixed."""
    diff = _write(tmp_path, _modify("src/b.txt"))
    monkeypatch.setattr(os, "sep", "\\")

    assert extract_changed_paths(diff, base_dir=base_dir)["modified"] == ["src\\b.txt"]


def test_result_is_keyed_by_change_type_and_text(tmp_path: Path) -> None:
    """The result uses ChangeType keys in definition order and still accepts texts."""
    diff = _write(tmp_path, _add("a.txt") + _modify("b.txt") + _delete("c.txt"))

    result = extract_changed_paths(diff)

    assert list(result) == [ChangeType.ADDED, ChangeType.MODIFIED, ChangeType.DELETED]
    for change_type in ChangeType:
        assert result[change_type] is result[change_type.value]
    assert result[ChangeType.ADDED] == ["a.txt"]


def test_empty_diff_still_has_every_change_type_key(tmp_path: Path) -> None:
    """All three ChangeType members are present with empty lists for an empty diff."""
    assert extract_changed_paths(_write(tmp_path, "")) == {
        change_type: [] for change_type in ChangeType
    }


def test_debug_logging_describes_processing(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Debug records name the diff file, base directory, each path and the totals."""
    diff = _write(tmp_path, _add("a.txt") + _modify("b.txt"))

    with caplog.at_level(logging.DEBUG, logger="diffpaths.paths"):
        extract_changed_paths(diff, base_dir="repo")

    messages = [record.getMessage() for record in caplog.records]
    assert f"Reading diff file: {diff}" in messages
    assert "Base directory: repo" in messages
    assert f"Collected added path: repo{os.sep}a.txt" in messages
    assert f"Collected modified path: repo{os.sep}b.txt" in messages
    assert "Found 1 added path(s)" in messages
    assert "Found 0 deleted path(s)" in messages


def test_debug_logging_reports_normalized_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """A path changed by normalization is logged with both spellings."""
    diff = _write(tmp_path, _modify("src/b.txt"))
    monkeypatch.setattr(os, "sep", "\\")

    with caplog.at_level(logging.DEBUG, logger="diffpaths.paths"):
        extract_changed_paths(diff)

    assert "Normalized path src/b.txt to src\\b.txt" in [
        record.getMessage() for record in caplog.records
    ]


def test_debug_logging_reports_absent_base_dir(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """The log states that no base directory was applied."""
    with caplog.at_level(logging.DEBUG, logger="diffpaths.paths"):
        extract_changed_paths(_write(tmp_path, _add("a.txt")))

    assert "Base directory: None" in [record.getMessage() for record in caplog.records]


def test_logging_level_does_not_change_the_result(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Results are identical with debug logging enabled and disabled."""
    diff = _write(tmp_path, _add("a.txt") + _modify("b.txt") + _delete("c.txt"))

    with caplog.at_level(logging.CRITICAL, logger="diffpaths.paths"):
        quiet = extract_changed_paths(diff, base_dir="repo")
    with caplog.at_level(logging.DEBUG, logger="diffpaths.paths"):
        verbose = extract_changed_paths(diff, base_dir="repo")

    assert quiet == verbose


def test_unusual_characters_are_logged_without_failing(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Paths with replacement or non-ASCII characters are logged and returned."""
    content = (
        b"diff --git a/ab\xff.txt b/ab\xff.txt\n"
        b"--- a/ab\xff.txt\n"
        b"+++ b/ab\xff.txt\n"
        b"@@ -1 +1 @@\n"
        b"-a\n"
        b"+b\n"
    ) + _add("日本語/ñ.txt").encode("utf-8")

    with caplog.at_level(logging.DEBUG, logger="diffpaths.paths"):
        result = extract_changed_paths(_write(tmp_path, content))

    assert result[ChangeType.MODIFIED] == ["ab\ufffd.txt"]
    assert result[ChangeType.ADDED] == [_os("日本語/ñ.txt")]
    assert any("ab\ufffd.txt" in record.getMessage() for record in caplog.records)


def test_invalid_diff_paths_are_logged_before_raising(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Each invalid input leaves an ERROR record and still raises its documented error."""
    special = _write(tmp_path, "", "special")
    cases = [
        (tmp_path / "missing.diff", FileNotFoundError, "does not exist"),
        (tmp_path, IsADirectoryError, "is a directory"),
    ]
    for path, error, text in cases:
        caplog.clear()
        with pytest.raises(error):
            extract_changed_paths(path)
        record = caplog.records[-1]
        assert record.levelno == logging.ERROR
        assert text in record.getMessage()
        assert str(path) in record.getMessage()

    caplog.clear()
    monkeypatch.setattr(Path, "is_file", lambda self: False)
    monkeypatch.setattr(Path, "is_dir", lambda self: False)
    with pytest.raises(ValueError):
        extract_changed_paths(special)
    assert caplog.records[-1].levelno == logging.ERROR
    assert "not a regular file" in caplog.records[-1].getMessage()
