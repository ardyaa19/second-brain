from brain.scanner import scan_directory


def test_scans_supported_files(tmp_path):
    (tmp_path / "notes.txt").write_text("hello")
    (tmp_path / "code.py").write_text("print('hello')")
    (tmp_path / "image.png").write_bytes(b"fake image")

    files = scan_directory(str(tmp_path))

    names = {file.name for file in files}

    assert "notes.txt" in names
    assert "code.py" in names
    assert "image.png" not in names