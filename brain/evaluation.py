"""Ranking metrics for comparing retrieval modes on labelled queries."""


def recall_at_k(results: list[str], relevant: set[str], k: int) -> float:
    return len(set(results[:k]) & relevant) / len(relevant) if relevant else 0.0


def reciprocal_rank(results: list[str], relevant: set[str]) -> float:
    return next((1 / i for i, r in enumerate(results, 1) if r in relevant), 0.0)
