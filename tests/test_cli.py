"""End-to-end tests for the argparse CLI in :mod:`devkit.cli`."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from devkit.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue().strip(), err.getvalue().strip()

    def test_uuid_and_version(self):
        code, out, _ = self.run_cli(["uuid", "2"])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.splitlines()), 2)
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            main(["--version"])

    def test_hash_and_b64(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.txt"
            path.write_bytes(b"abc")
            code, out, _ = self.run_cli(["hash", str(path)])
            self.assertEqual(code, 0)
            self.assertEqual(out, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        code, out, _ = self.run_cli(["b64", "encode", "hello"])
        self.assertEqual((code, out), (0, "aGVsbG8="))
        code, out, _ = self.run_cli(["b64", "decode", "aGVsbG8="])
        self.assertEqual((code, out), (0, "hello"))
        code, _, err = self.run_cli(["b64", "decode", "%%%"])
        self.assertEqual(code, 1)
        self.assertIn("invalid base64", err)

    def test_json_and_slug(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.json"
            path.write_text(json.dumps({"a": {"b": 42}}))
            code, out, _ = self.run_cli(["json", "get", str(path), "a.b"])
            self.assertEqual((code, out), (0, "42"))
            code, out, _ = self.run_cli(["json", "pretty", str(path)])
            self.assertEqual(code, 0)
            self.assertIn('"b": 42', out)
        code, out, _ = self.run_cli(["slug", "Hello, World!"])
        self.assertEqual((code, out), (0, "hello-world"))

    def test_password(self):
        code, out, _ = self.run_cli(["passwd", "--length", "10", "--no-symbols"])
        self.assertEqual(code, 0)
        self.assertEqual(len(out), 10)


if __name__ == "__main__":
    unittest.main()
