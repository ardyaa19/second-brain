from collections import defaultdict

from brain.models import DocumentChunk
from brain.search.tokenizer import tokenize


class InvertedIndex:
    def __init__(self):
        self.index = defaultdict(set)
        self.chunks = {}

    def add(self, chunk: DocumentChunk) -> None:
        self.chunks[chunk.id] = chunk
        
        tokens = tokenize(chunk.text)

        for token in tokens:
            self.index[token].add(chunk.id)

    def search(self, query: str) -> set[str]:
        tokens = tokenize(query)

        if not tokens:
            return set()

        matching_chunks = []

        for token in tokens:
            matching_chunks.append(self.index.get(token, set()))

        result = matching_chunks[0].copy()

        for matches in matching_chunks[1:]:
            result &= matches

        return result