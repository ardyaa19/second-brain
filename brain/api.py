"""REST API and web page. Intended for local use only."""
import os
import threading
from dataclasses import asdict
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .indexer import index_directory
from .search.engine import SearchEngine
from .storage import Storage


class IndexRequest(BaseModel):
    directory: str


def create_app(database: str | None = None) -> FastAPI:
    app = FastAPI(title="Second Brain")
    # Blocks DNS-rebinding requests to this local server.
    app.add_middleware(TrustedHostMiddleware,
                       allowed_hosts=["localhost", "127.0.0.1", "testserver"])
    storage = Storage(database or os.getenv("BRAIN_DB", "brain.db"))
    lock = threading.Lock()
    state = {"engine": SearchEngine(storage.load_chunks())}

    @app.get("/")
    def home():
        return FileResponse(Path(__file__).parent / "web" / "index.html")

    @app.post("/api/index")
    def index(request: IndexRequest):
        with lock:
            try:
                summary = index_directory(request.directory, storage)
            except (FileNotFoundError, NotADirectoryError) as error:
                raise HTTPException(status_code=400, detail=str(error))
            state["engine"] = SearchEngine(storage.load_chunks())
        return summary

    @app.get("/api/search")
    def search(q: str = Query(min_length=1),
               mode: Literal["tfidf", "bm25", "semantic", "hybrid"] = "hybrid",
               limit: int = Query(5, ge=1, le=50)):
        return [asdict(r) for r in state["engine"].search(q, mode, limit)]

    return app
