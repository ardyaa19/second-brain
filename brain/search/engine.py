"""Keyword, semantic and hybrid retrieval over stored chunks."""
from dataclasses import dataclass

from brain.models import DocumentChunk
from brain.search.bm25 import BM25Ranker
from brain.search.index import InvertedIndex
from brain.search.ranker import TFIDFRanker
from brain.search.semantic import LSAModel

MODES = ("tfidf", "bm25", "semantic", "hybrid")


@dataclass
class SearchResult:
    path: str
    chunk_index: int
    score: float
    snippet: str


class SearchEngine:
    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks
        self.index = InvertedIndex()
        for chunk in chunks:
            self.index.add(chunk)
        self.tfidf = TFIDFRanker(chunks)
        self.bm25 = BM25Ranker(chunks)
        self.lsa = LSAModel([c.text for c in chunks]) if chunks else None

    def _keyword(self, query, ranker):
        matches = self.index.search(query)
        scored = [(c.id, ranker.score(query, c)) for c in self.chunks if c.id in matches]
        return sorted(scored, key=lambda item: item[1], reverse=True)

    def _semantic(self, query):
        if self.lsa is None:
            return []
        scored = zip((c.id for c in self.chunks), self.lsa.similarities(query))
        return sorted((s for s in scored if s[1] > 0.05),
                      key=lambda item: item[1], reverse=True)

    def search(self, query: str, mode: str = "hybrid", limit: int = 5):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")

        if mode == "tfidf":
            ranked = self._keyword(query, self.tfidf)
        elif mode == "bm25":
            ranked = self._keyword(query, self.bm25)
        elif mode == "semantic":
            ranked = self._semantic(query)
        else:  # reciprocal rank fusion of BM25 and LSA
            fused = {}
            for ranking in (self._keyword(query, self.bm25), self._semantic(query)):
                for rank, (chunk_id, _) in enumerate(ranking, start=1):
                    fused[chunk_id] = fused.get(chunk_id, 0) + 1 / (60 + rank)
            ranked = sorted(fused.items(), key=lambda item: item[1], reverse=True)

        by_id = self.index.chunks
        return [
            SearchResult(str(by_id[i].document.metadata.path), by_id[i].chunk_index,
                         round(float(score), 4), by_id[i].text[:200])
            for i, score in ranked[:limit]
        ]
