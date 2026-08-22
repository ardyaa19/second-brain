from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class FileMetadata:
    path: Path
    name: str
    extension: str
    size: int
    modified_at: datetime

@dataclass
class Document:
    metadata: FileMetadata
    text: str

@dataclass
class DocumentChunk:
    document: Document
    text: str
    chunk_index: int

    @property
    def id(self) -> str:
        return f"{self.document.metadata.path}:{self.chunk_index}"