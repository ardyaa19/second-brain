import math

from brain.search.ranker import TFIDFRanker
from brain.search.tokenizer import tokenize


class BM25Ranker(TFIDFRanker):
    """Okapi BM25: TF saturation plus document length normalisation."""

    def __init__(self, chunks, k1: float = 1.5, b: float = 0.75):
        super().__init__(chunks)
        self.k1, self.b = k1, b
        self.lengths = {i: sum(tf.values()) for i, tf in self.term_frequencies.items()}
        self.average_length = sum(self.lengths.values()) / max(len(self.lengths), 1)

    def _idf(self, token: str) -> float:
        df = self.document_frequencies.get(token, 0)
        return math.log(1 + (self.document_count - df + 0.5) / (df + 0.5))

    def score(self, query, chunk) -> float:
        frequencies = self.term_frequencies.get(chunk.id, {})
        length = self.lengths.get(chunk.id, 0)
        score = 0.0
        for token in tokenize(query):
            tf = frequencies.get(token, 0)
            if tf:
                norm = 1 - self.b + self.b * length / self.average_length
                score += self._idf(token) * tf * (self.k1 + 1) / (tf + self.k1 * norm)
        return score
