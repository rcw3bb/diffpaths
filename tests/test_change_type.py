"""Tests for the change type enumeration.

Author: Ron Webb
Since: 1.0.0
"""

import diffpaths
from diffpaths import ChangeType


def test_members_and_values() -> None:
    """The enumeration has exactly the three categories with their text values."""
    assert {member.name: member.value for member in ChangeType} == {
        "ADDED": "added",
        "MODIFIED": "modified",
        "DELETED": "deleted",
    }


def test_members_equal_and_hash_like_their_text() -> None:
    """Members can be used interchangeably with the plain texts as dictionary keys."""
    for member in ChangeType:
        assert member == member.value
        assert hash(member) == hash(member.value)
    assert {"added": 1}[ChangeType.ADDED] == 1


def test_package_exports_change_type() -> None:
    """The enumeration is exposed from the package root."""
    assert diffpaths.ChangeType is ChangeType
    assert "ChangeType" in diffpaths.__all__
