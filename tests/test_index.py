from datetime import datetime
from pathlib import Path

from brain.models import Document, DocumentChunk, FileMetadata
from brain.search.index import InvertedIndex


def create_chunk(path: str, text: str, index: int = 0):
    metadata = FileMetadata(
        path=Path(path),
        name=Path(path).name,
        extension=".txt",
        size=len(text),
        modified_at=datetime.now(),
    )

    document = Document(
        metadata=metadata,
        text=text,
    )

    return DocumentChunk(
        document=document,
        text=text,
        chunk_index=index,
    )


def test_index_search():
    chunk1 = create_chunk(
        "dijkstra.txt",
        "Dijkstra finds shortest paths",
    )

    chunk2 = create_chunk(
        "priority.txt",
        "Dijkstra uses a priority queue",
    )

    chunk3 = create_chunk(
        "bellman.txt",
        "Bellman Ford finds shortest paths",
    )

    index = InvertedIndex()

    index.add(chunk1)
    index.add(chunk2)
    index.add(chunk3)

    results = index.search("dijkstra shortest")

    assert chunk1.id in results
    assert chunk2.id not in results
    assert chunk3.id not in results