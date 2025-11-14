"""
Project Path Bootstrapper.

This module's single responsibility is to configure the Python `sys.path`
to allow standalone scripts (in /scripts) to import modules from the main
application (in /src).

Any script in the /scripts directory should import this module *first*.
"""

import sys
from pathlib import Path


def setup_project_paths() -> tuple[Path, Path]:
    """
    Calculates and appends the project's 'src' and 'scripts' directories
    to the system path.

    This assumes this bootstrap.py file is located in the 'scripts' directory,
    one level down from the project root.

    Returns:
        tuple[Path, Path]: A tuple containing (project_root, src_dir)
    """
    # Path(__file__) = D:\COVIDER\scripts\bootstrap.py
    # .parent = D:\COVIDER\scripts
    scripts_dir = Path(__file__).resolve().parent

    # .parent.parent = D:\COVIDER
    project_root = scripts_dir.parent

    # src_dir = D:\COVIDER\src
    src_dir = project_root / "src"

    # Add 'src' directory to path
    if str(src_dir) not in sys.path:
        sys.path.append(str(src_dir))

    # Add 'scripts' directory to path (for importing submodules like 'data_acquisition')
    if str(scripts_dir) not in sys.path:
        sys.path.append(str(scripts_dir))

    return project_root, src_dir
