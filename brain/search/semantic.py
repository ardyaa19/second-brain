"""Latent Semantic Analysis: TF-IDF vectors reduced with truncated SVD."""
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


class LSAModel:
    def __init__(self, texts: list[str], dimensions: int = 100):
        self.vectorizer = TfidfVectorizer(sublinear_tf=True, stop_words="english")
        self.svd = None
        try:
            matrix = self.vectorizer.fit_transform(texts)
        except ValueError:  # no usable vocabulary
            self.vectors = None
            return
        size = min(dimensions, min(matrix.shape) - 1)
        if size >= 2:
            self.svd = TruncatedSVD(n_components=size, random_state=42)
            matrix = self.svd.fit_transform(matrix)
        self.vectors = normalize(matrix)

    def similarities(self, query: str) -> list[float]:
        if self.vectors is None:
            return []
        vector = self.vectorizer.transform([query])
        if self.svd is not None:
            vector = self.svd.transform(vector)
        scores = self.vectors @ normalize(vector).T
        if hasattr(scores, "toarray"):
            scores = scores.toarray()
        return scores.ravel().tolist()
