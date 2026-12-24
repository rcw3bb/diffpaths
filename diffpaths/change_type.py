"""Change categories of a file in a Git diff.

Author: Ron Webb
Since: 1.0.0
"""

from enum import StrEnum


class ChangeType(StrEnum):
    """Category of change a Git diff reports for a file.

    Author: Ron Webb
    Since: 1.0.0
    """

    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"
