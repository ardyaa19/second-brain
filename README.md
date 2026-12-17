# Second Brain

Local document search over text, code, PDF and DOCX files.

- Incremental, multithreaded indexing into SQLite
- TF-IDF, BM25, LSA (TF-IDF + truncated SVD) and hybrid rank-fusion search
- FastAPI REST API with a small JavaScript front end

## Run

    pip install -r requirements.txt
    python -m brain.cli index path/to/notes
    python -m brain.cli search "shortest paths"
    python -m brain.cli serve      # http://127.0.0.1:8000

## Test

    pip install -r requirements-dev.txt
    pytest

## Limits

The search index is rebuilt in memory after each indexing run, so it suits personal-sized collections.
LSA captures word co-occurrence; it is not a neural embedding model.
In Docker, only folders mounted into the container can be indexed.
