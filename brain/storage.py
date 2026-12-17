"""SQLite persistence for indexed files and their chunks."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .models import Document, DocumentChunk, FileMetadata

SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL UNIQUE,
    size INTEGER NOT NULL,
    modified_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
    file_id INTEGER NOT NULL REFERENCES files(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    PRIMARY KEY (file_id, chunk_index)
);
"""


class Storage:
    def __init__(self, path: str = "brain.db"):
        self.path = path
        with self._connect() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:  # one transaction: commit, or roll back on error
                yield db
        finally:
            db.close()

    def signatures(self) -> dict[str, tuple[int, float]]:
        with self._connect() as db:
            rows = db.execute("SELECT path, size, modified_at FROM files")
            return {path: (size, mtime) for path, size, mtime in rows}

    def replace(self, metadata: FileMetadata, chunks: list[str]) -> None:
        path = str(metadata.path)
        with self._connect() as db:
            db.execute("DELETE FROM files WHERE path = ?", (path,))
            file_id = db.execute(
                "INSERT INTO files (path, size, modified_at) VALUES (?, ?, ?)",
                (path, metadata.size, metadata.modified_at.timestamp()),
            ).lastrowid
            db.executemany(
                "INSERT INTO chunks VALUES (?, ?, ?)",
                [(file_id, i, text) for i, text in enumerate(chunks)],
            )

    def delete(self, paths: list[str]) -> None:
        with self._connect() as db:
            db.executemany("DELETE FROM files WHERE path = ?", [(p,) for p in paths])

    def load_chunks(self) -> list[DocumentChunk]:
        query = """
            SELECT f.path, f.size, f.modified_at, c.chunk_index, c.text
            FROM chunks c JOIN files f ON f.id = c.file_id
            ORDER BY f.path, c.chunk_index
        """
        with self._connect() as db:
            rows = db.execute(query).fetchall()

        chunks = []
        for path, size, mtime, index, text in rows:
            file = Path(path)
            metadata = FileMetadata(file, file.name, file.suffix.lower(), size,
                                    datetime.fromtimestamp(mtime))
            chunks.append(DocumentChunk(Document(metadata, text), text, index))
        return chunks
