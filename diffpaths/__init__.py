"""Extracts the added, modified, and deleted file paths from a Git diff file.

Author: Ron Webb
Since: 1.0.0
"""

from env_dir_bootstrap import EnvDirBootstrap

__app_name__ = "diffpaths"
__version__ = "1.0.0"

_bootstrapper = EnvDirBootstrap(
    env_var="DIFFPATHS_CONFIG_DIR",
    resources=["logging.ini"],
    package="diffpaths",
)

_bootstrapper.setup()

CONF_DIR = str(_bootstrapper.get_dir())

from .change_type import ChangeType  # pylint: disable=wrong-import-position
from .paths import extract_changed_paths  # pylint: disable=wrong-import-position

__all__ = [
    "CONF_DIR",
    "ChangeType",
    "__app_name__",
    "__version__",
    "extract_changed_paths",
]
