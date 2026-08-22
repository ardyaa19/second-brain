from brain.search.tokenizer import tokenize


def test_tokenize():
    text = "Dijkstra's Algorithm uses O(E log V)"

    tokens = tokenize(text)

    assert "dijkstra" in tokens
    assert "algorithm" in tokens
    assert "log" in tokens