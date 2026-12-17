import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .extractors import build_document
from .scanner import scan_directory
from .storage import Storage
from .text_processing import chunk_document

logger = logging.getLogger(__name__)
_pdf_lock = threading.Lock()  # PyMuPDF is not thread-safe


def _extract(metadata):
    try:
        if metadata.extension == ".pdf":
            with _pdf_lock:
                document = build_document(metadata)
        else:
            document = build_document(metadata)
        return metadata, [c.text for c in chunk_document(document)]
    except Exception as error:  # one bad file must not stop the run
        logger.warning("Skipping %s: %s", metadata.path, error)
        return metadata, None


def index_directory(root: str, storage: Storage, workers: int = 4) -> dict[str, int]:
    root_path = Path(root).resolve()
    files = scan_directory(str(root_path))
    known = storage.signatures()

    changed = [
        f for f in files
        if known.get(str(f.path)) != (f.size, f.modified_at.timestamp())
    ]
    present = {str(f.path) for f in files}
    removed = [
        p for p in known
        if Path(p).is_relative_to(root_path) and p not in present
    ]

    indexed = failed = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for metadata, chunks in pool.map(_extract, changed):
            if chunks is None:
                failed += 1
                removed.append(str(metadata.path))
            else:
                storage.replace(metadata, chunks)
                indexed += 1
    storage.delete(removed)

    return {"indexed": indexed, "unchanged": len(files) - len(changed),
            "failed": failed, "removed": len(removed) - failed}
