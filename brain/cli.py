import argparse

from .scanner import scan_directory


def main():
    parser = argparse.ArgumentParser(
        description="Second Brain - local file intelligence"
    )

    subparsers = parser.add_subparsers(dest="command")

    index_parser = subparsers.add_parser(
        "index",
        help="Scan a directory"
    )

    index_parser.add_argument(
        "directory",
        help="Directory to scan"
    )

    args = parser.parse_args()

    if args.command == "index":
        files = scan_directory(args.directory)

        print("\n🧠 Second Brain")
        print(f"\nScanning: {args.directory}")
        print(f"Found {len(files)} supported files\n")

        for file in files[:20]:
            print(
                f"{file.extension:6} "
                f"{file.size:10} bytes "
                f"{file.path}"
            )


if __name__ == "__main__":
    main()