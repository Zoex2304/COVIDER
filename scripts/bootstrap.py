import sys
from pathlib import Path


def setup_project_paths() -> tuple[Path, Path]:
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
