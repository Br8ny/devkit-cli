"""Unit tests for the pure helpers in :mod:`devkit.core`."""

from __future__ import annotations

import json
import string
import tempfile
import unittest
import uuid
from pathlib import Path

from devkit import core


class CoreTests(unittest.TestCase):
    def test_generate_uuids(self):
        values = core.generate_uuids(3)
        self.assertEqual(len(values), 3)
        for value in values:
            self.assertEqual(str(uuid.UUID(value)), value)
        self.assertEqual(len(set(values)), 3)
        with self.assertRaises(ValueError):
            core.generate_uuids(0)

    def test_hash_file_known_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hello.txt"
            path.write_bytes(b"hello")
            self.assertEqual(
                core.hash_file(path, "sha256"),
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
            )
            self.assertEqual(core.hash_file(path, "md5"), "5d41402abc4b2a76b9719d911017c592")
        with self.assertRaises(ValueError):
            core.hash_file(__file__, "nope")

    def test_b64_roundtrip_and_invalid(self):
        text = "héllo devkit ✓"
        self.assertEqual(core.b64_decode(core.b64_encode(text)), text)
        with self.assertRaises(ValueError):
            core.b64_decode("!!!not-base64!!!")

    def test_json_pretty_and_get(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.json"
            path.write_text(json.dumps({"user": {"name": "Br8ny", "tags": ["a", "b"]}, "ok": True}))
            self.assertIn('"name": "Br8ny"', core.json_pretty(path))
            self.assertEqual(core.json_get(path, ["user", "name"]), "Br8ny")
            self.assertEqual(core.json_get(path, ["user", "tags", "1"]), "b")
            self.assertEqual(core.json_get(path, ["ok"]), "true")
            with self.assertRaises(KeyError):
                core.json_get(path, ["missing"])

    def test_generate_password(self):
        password = core.generate_password(20)
        self.assertEqual(len(password), 20)
        self.assertTrue(any(c in string.ascii_lowercase for c in password))
        self.assertTrue(any(c in string.ascii_uppercase for c in password))
        self.assertTrue(any(c in string.digits for c in password))
        self.assertTrue(any(c in core.SYMBOLS for c in password))
        plain = core.generate_password(12, use_symbols=False)
        self.assertFalse(any(c in core.SYMBOLS for c in plain))
        with self.assertRaises(ValueError):
            core.generate_password(4)

    def test_slugify(self):
        self.assertEqual(core.slugify("  Hello, World! "), "hello-world")
        self.assertEqual(core.slugify("C++ & Python 3.14"), "c-python-3-14")
        self.assertEqual(core.slugify("---"), "")


if __name__ == "__main__":
    unittest.main()
