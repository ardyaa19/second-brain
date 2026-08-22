import math
from collections import Counter

from brain.models import DocumentChunk
from brain.search.tokenizer import tokenize


class TFIDFRanker:
    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks
        self.document_count = len(chunks)

        self.term_frequencies = {}
        self.document_frequencies = Counter()

        self._build_statistics()

    def _build_statistics(self):
        for chunk in self.chunks:
            tokens = tokenize(chunk.text)
            frequencies = Counter(tokens)

            self.term_frequencies[chunk.id] = frequencies

            for token in frequencies:
                self.document_frequencies[token] += 1

    def _idf(self, token: str) -> float:
        document_frequency = self.document_frequencies.get(token, 0)

        if document_frequency == 0:
            return 0.0

        return math.log(
            self.document_count / document_frequency
        )

    def score(self, query: str, chunk: DocumentChunk) -> float:
        query_tokens = tokenize(query)

        frequencies = self.term_frequencies.get(chunk.id, {})

        score = 0.0

        for token in query_tokens:
            tf = frequencies.get(token, 0)

            if tf == 0:
                continue

            score += tf * self._idf(token)

        return score