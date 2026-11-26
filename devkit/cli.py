"""Argparse-based command line interface for devkit."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from . import __version__, core


def build_parser() -> argparse.ArgumentParser:
    """Build and return the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="devkit",
        description="A zero-dependency CLI utility belt for everyday developer tasks.",
    )
    parser.add_argument("--version", action="version", version=f"devkit {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_uuid = sub.add_parser("uuid", help="generate random UUID v4 values")
    p_uuid.add_argument("count", nargs="?", type=int, default=1, help="how many to generate (default: 1)")

    p_hash = sub.add_parser("hash", help="hash a file")
    p_hash.add_argument("file", help="path to the file")
    p_hash.add_argument(
        "-a", "--algo", default="sha256", choices=sorted(core.ALGORITHMS),
        help="hash algorithm (default: sha256)",
    )

    p_b64 = sub.add_parser("b64", help="base64 encode or decode text")
    p_b64.add_argument("action", choices=("encode", "decode"))
    p_b64.add_argument("text", help="text to encode or decode")

    p_json = sub.add_parser("json", help="pretty-print or query a JSON file")
    jsub = p_json.add_subparsers(dest="json_action", required=True)
    jp = jsub.add_parser("pretty", help="pretty-print a JSON file")
    jp.add_argument("file", help="path to a .json file")
    jg = jsub.add_parser("get", help="get a value by dotted path, e.g. user.name")
    jg.add_argument("file", help="path to a .json file")
    jg.add_argument("path", help="dotted path; numeric keys index into lists")

    p_pass = sub.add_parser("passwd", help="generate a random password")
    p_pass.add_argument("-l", "--length", type=int, default=16, help="length, minimum 8 (default: 16)")
    p_pass.add_argument("--no-symbols", action="store_true", help="omit punctuation characters")

    p_slug = sub.add_parser("slug", help="slugify text into a URL-safe string")
    p_slug.add_argument("text", help="text to slugify")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI. Returns a process-style exit code."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "uuid":
            for value in core.generate_uuids(args.count):
                print(value)
        elif args.command == "hash":
            print(core.hash_file(args.file, args.algo))
        elif args.command == "b64":
            print(core.b64_encode(args.text) if args.action == "encode" else core.b64_decode(args.text))
        elif args.command == "json":
            if args.json_action == "pretty":
                print(core.json_pretty(args.file))
            else:
                keys = [part for part in args.path.split(".") if part]
                print(core.json_get(args.file, keys))
        elif args.command == "passwd":
            print(core.generate_password(args.length, not args.no_symbols))
        elif args.command == "slug":
            print(core.slugify(args.text))
        return 0
    except (ValueError, KeyError, IndexError, OSError) as exc:
        print(f"devkit: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
