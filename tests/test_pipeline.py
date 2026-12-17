from fastapi.testclient import TestClient

from brain.api import create_app
from brain.evaluation import recall_at_k, reciprocal_rank
from brain.indexer import index_directory
from brain.search.engine import MODES, SearchEngine
from brain.storage import Storage


def make_notes(folder):
    folder.mkdir()
    (folder / "graphs.txt").write_text("Dijkstra finds shortest paths using a priority queue")
    (folder / "finance.txt").write_text("Black Scholes prices a European call option")
    (folder / "bad.pdf").write_bytes(b"not a pdf")


def test_incremental_indexing(tmp_path):
    notes = tmp_path / "notes"
    make_notes(notes)
    storage = Storage(str(tmp_path / "t.db"))

    first = index_directory(str(notes), storage)
    assert (first["indexed"], first["failed"]) == (2, 1)
    assert index_directory(str(notes), storage)["unchanged"] == 2

    (notes / "finance.txt").unlink()
    assert index_directory(str(notes), storage)["removed"] == 1
    assert len(storage.load_chunks()) == 1


def test_every_mode_ranks_relevant_file_first(tmp_path):
    notes = tmp_path / "notes"
    make_notes(notes)
    storage = Storage(str(tmp_path / "t.db"))
    index_directory(str(notes), storage)
    engine = SearchEngine(storage.load_chunks())

    for mode in MODES:
        assert engine.search("shortest paths", mode)[0].path.endswith("graphs.txt")


def test_empty_index():
    assert SearchEngine([]).search("anything") == []


def test_api(tmp_path):
    notes = tmp_path / "notes"
    make_notes(notes)
    client = TestClient(create_app(str(tmp_path / "t.db")))

    assert client.get("/").status_code == 200
    assert client.post("/api/index", json={"directory": str(notes)}).status_code == 200
    assert client.get("/api/search", params={"q": "option"}).json()
    assert client.post("/api/index", json={"directory": "/no/such"}).status_code == 400
    assert client.get("/api/search", params={"q": "x", "mode": "bad"}).status_code == 422
    assert client.get("/", headers={"host": "evil.example"}).status_code == 400


def test_metrics():
    assert recall_at_k(["a", "b"], {"b", "c"}, 2) == 0.5
    assert reciprocal_rank(["a", "b"], {"b"}) == 0.5
