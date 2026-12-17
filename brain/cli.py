import argparse

from .indexer import index_directory
from .search.engine import MODES, SearchEngine
from .storage import Storage


def main():
    parser = argparse.ArgumentParser(description="Second Brain - local file intelligence")
    parser.add_argument("--db", default="brain.db", help="SQLite database file")
    commands = parser.add_subparsers(dest="command", required=True)

    index = commands.add_parser("index", help="Index a directory")
    index.add_argument("directory")

    search = commands.add_parser("search", help="Search indexed files")
    search.add_argument("query")
    search.add_argument("--mode", choices=MODES, default="hybrid")
    search.add_argument("--limit", type=int, default=5)

    commands.add_parser("serve", help="Start the web app on localhost:8000")
    args = parser.parse_args()

    if args.command == "index":
        print(index_directory(args.directory, Storage(args.db)))
    elif args.command == "search":
        engine = SearchEngine(Storage(args.db).load_chunks())
        for result in engine.search(args.query, args.mode, args.limit):
            print(f"{result.score:8.4f}  {result.path} [chunk {result.chunk_index}]")
    else:
        import uvicorn

        from .api import create_app
        uvicorn.run(create_app(args.db), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
