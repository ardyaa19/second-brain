from brain.extractors import extract_text


def test_extracts_text_file(tmp_path):
    file = tmp_path / "notes.txt"
    file.write_text("Dijkstra uses a priority queue.")

    text = extract_text(file)

    assert "Dijkstra" in text
    assert "priority queue" in text