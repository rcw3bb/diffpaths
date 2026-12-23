"""Extracts the added, modified, and deleted file paths from a Git diff file.

Author: Ron Webb
Since: 1.0.0
"""

from env_dir_bootstrap import EnvDirBootstrap

from .paths import extract_changed_paths

__app_name__ = "diffpaths"
__version__ = "1.0.0"

_bootstrapper = EnvDirBootstrap(
    env_var="DIFFPATHS_CONFIG_DIR",
    resources=["logging.ini"],
    package="diffpaths",
)

_bootstrapper.setup()

CONF_DIR = str(_bootstrapper.get_dir())

__all__ = ["CONF_DIR", "__app_name__", "__version__", "extract_changed_paths"]
