# devkit-cli

[![CI](https://github.com/Br8ny/devkit-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/Br8ny/devkit-cli/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A small, **zero-dependency** command line utility belt for everyday developer tasks. No `jq`, no `openssl`, no third-party packages — just Python's standard library and six tools you actually reach for.

## Features

| Command | What it does | Example |
| --- | --- | --- |
| `uuid` | Generate random UUID v4 values | `devkit uuid 5` |
| `hash` | Hash a file (md5/sha1/sha256/sha512) | `devkit hash app.zip -a sha512` |
| `b64` | Base64 encode or decode UTF-8 text | `devkit b64 encode "hello"` |
| `json pretty` | Pretty-print a JSON file | `devkit json pretty data.json` |
| `json get` | Query a value by dotted path | `devkit json get data.json user.name` |
| `passwd` | Generate a secure random password | `devkit passwd -l 20` |
| `slug` | Make a URL-safe slug from text | `devkit slug "Hello, World!"` |

## Quick start

```bash
git clone https://github.com/Br8ny/devkit-cli.git
cd devkit-cli
python -m devkit.cli --help
```

Optional — install it as a real `devkit` command:

```bash
python -m pip install -e .
devkit --help
```

No install needed: `python -m devkit.cli <command>` works from the repo root.

## Usage

```bash
# UUIDs
devkit uuid            # one UUID
devkit uuid 10         # ten UUIDs, one per line

# File hashing — reads in 1 MiB chunks, so large files are fine
devkit hash photo.jpg                  # sha256 by default
devkit hash photo.jpg -a md5

# Base64 (UTF-8 text)
devkit b64 encode "héllo"
devkit b64 decode "aMOp bGxv"          # invalid input exits 1 with a clear message

# JSON
devkit json pretty config.json
devkit json get config.json database.host
devkit json get config.json servers.0.name     # numeric keys index lists
devkit json get config.json features           # objects/arrays print as JSON

# Passwords — cryptographically random, guaranteed one of each character class
devkit passwd                          # 16 chars with symbols
devkit passwd -l 24 --no-symbols       # 24 alphanumeric chars

# Slugs
devkit slug "C++ & Python 3.14"        # -> c-python-3-14
```

Every command writes its result to stdout and errors to stderr with exit code `1`.

## Project structure

```
devkit-cli/
├── devkit/
│   ├── __init__.py     # version
│   ├── core.py         # pure, testable helper functions
│   └── cli.py          # argparse wiring and error handling
├── tests/
│   ├── test_core.py    # helper unit tests
│   └── test_cli.py     # end-to-end CLI tests
├── .github/workflows/ci.yml
├── pyproject.toml
└── README.md
```

Logic lives in `core.py` so it stays testable without touching the CLI. `cli.py` only parses arguments and turns exceptions into friendly messages.

## Development

```bash
python -m unittest discover -s tests -v
python -m compileall -q devkit tests
```

CI runs the same two commands on Python 3.10 through 3.13.

## Limitations

- Standard library only by design — no external hashing or JSON libraries.
- `b64 decode` expects UTF-8 text; arbitrary binary payloads are out of scope.
- `json get` treats numeric path components as indices **only** when walking a list, so a dict key like `"0"` is still looked up as a key.
- `passwd` uses `secrets` and is suitable for real credentials; the generated password is printed to stdout, so be mindful of shell history and screen sharing.
- This is a convenience tool, not a replacement for `jq` on complex JSON filters or `openssl` for certificate work.

## License

MIT — see [LICENSE](LICENSE).
