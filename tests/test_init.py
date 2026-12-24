"""Tests for the diffpaths package bootstrap.

Author: Ron Webb
Since: 1.0.0
"""

import importlib
from pathlib import Path

import pytest

import diffpaths


def test_version_matches_pyproject() -> None:
    """The package version must equal the version declared in pyproject.toml."""
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    assert f'version = "{diffpaths.__version__}"' in pyproject.read_text(
        encoding="utf-8"
    )


def test_package_exports_change_type() -> None:
    """The change type enumeration is exposed from the package root."""
    assert "ChangeType" in diffpaths.__all__
    assert diffpaths.ChangeType.ADDED == "added"


def test_bootstrap_exposes_conf_dir_with_logging_ini(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The configuration directory is bootstrapped with logging.ini and exposed as CONF_DIR."""
    monkeypatch.setenv("DIFFPATHS_CONFIG_DIR", str(tmp_path))

    reloaded = importlib.reload(diffpaths)

    assert Path(reloaded.CONF_DIR) == tmp_path
    assert (tmp_path / "logging.ini").is_file()
