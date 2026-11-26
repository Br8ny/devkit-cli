"""Pure, dependency-free helpers behind the ``devkit`` CLI."""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
import secrets
import string
import uuid
from pathlib import Path
from typing import Any

ALGORITHMS = frozenset({"md5", "sha1", "sha256", "sha512"})
SYMBOLS = "!@#$%^&*()-_=+[]{}:,.?"
_SLUG_STRIP = re.compile(r"[^a-z0-9]+")


def generate_uuids(count: int = 1) -> list[str]:
    """Return *count* random UUID v4 strings."""
    if count < 1:
        raise ValueError("count must be at least 1")
    return [str(uuid.uuid4()) for _ in range(count)]


def hash_file(path: str | Path, algo: str = "sha256") -> str:
    """Hash a file in chunks and return its lowercase hex digest."""
    algo = algo.lower()
    if algo not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm {algo!r}; choose from {', '.join(sorted(ALGORITHMS))}")
    digest = hashlib.new(algo)
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def b64_encode(text: str) -> str:
    """Base64-encode UTF-8 text."""
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def b64_decode(text: str) -> str:
    """Decode base64 text back to UTF-8, raising ValueError on bad input."""
    try:
        return base64.b64decode(text, validate=True).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError) as exc:
        raise ValueError("invalid base64 input") from exc


def _load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def json_pretty(path: str | Path) -> str:
    """Load a JSON file and return an indented, human-readable string."""
    return json.dumps(_load_json(path), indent=2, ensure_ascii=False)


def json_get(path: str | Path, keys: list[str]) -> str:
    """Walk a dotted key path through a JSON document and return the value.

    Dict keys are looked up directly; for lists, a numeric key is an index.
    Non-string leaves are emitted as JSON so the CLI output stays unambiguous.
    """
    current = _load_json(path)
    for key in keys:
        if isinstance(current, dict):
            if key not in current:
                raise KeyError(f"key {key!r} not found")
            current = current[key]
        elif isinstance(current, list) and key.isdigit():
            index = int(key)
            if index >= len(current):
                raise IndexError(f"index {index} out of range")
            current = current[index]
        else:
            raise KeyError(f"cannot descend into {type(current).__name__} with {key!r}")
    if isinstance(current, str):
        return current
    if current is None or isinstance(current, (int, float, bool)):
        return str(current).lower() if isinstance(current, bool) else str(current)
    return json.dumps(current, ensure_ascii=False)


def generate_password(length: int = 16, use_symbols: bool = True) -> str:
    """Generate a cryptographically random password with varied character classes."""
    if length < 8:
        raise ValueError("password length must be at least 8")
    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if use_symbols:
        groups.append(SYMBOLS)
    alphabet = "".join(groups)
    chars = [secrets.choice(group) for group in groups]
    chars.extend(secrets.choice(alphabet) for _ in range(length - len(chars)))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def slugify(text: str) -> str:
    """Turn arbitrary text into a lowercase, hyphen-separated URL slug."""
    return _SLUG_STRIP.sub("-", text.lower().strip()).strip("-")
