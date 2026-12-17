from pathlib import Path
from datetime import datetime

from .config import SUPPORTED_EXTENSIONS
from .config import IGNORED_DIRECTORIES
from .models import FileMetadata


def scan_directory(root: str) -> list[FileMetadata]:
    root_path = Path(root)

    if not root_path.exists():
        raise FileNotFoundError(f"Directory does not exist: {root}")

    if not root_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {root}")

    files = []

    for path in root_path.rglob("*"):
        if any(part in IGNORED_DIRECTORIES for part in path.relative_to(root_path).parts):
            continue

        if not path.is_file():
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        metadata = FileMetadata(
            path=path,
            name=path.name,
            extension=path.suffix.lower(),
            size=path.stat().st_size,
            modified_at=datetime.fromtimestamp(path.stat().st_mtime),
        )

        files.append(metadata)

    return files