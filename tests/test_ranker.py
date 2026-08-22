from datetime import datetime
from pathlib import Path

from brain.models import Document, DocumentChunk, FileMetadata
from brain.search.ranker import TFIDFRanker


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

def test_tfidf_prefers_repeated_term():
    chunk1 = create_chunk(
        "a.txt",
        "dijkstra dijkstra dijkstra",
    )

    chunk2 = create_chunk(
        "b.txt",
        "dijkstra",
    )

    chunk3 = create_chunk(
        "c.txt",
        "bellman ford shortest path",
    )

    ranker = TFIDFRanker([chunk1, chunk2, chunk3])

    score1 = ranker.score("dijkstra", chunk1)
    score2 = ranker.score("dijkstra", chunk2)

    assert score1 > score2