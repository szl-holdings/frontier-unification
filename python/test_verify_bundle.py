import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from verify_bundle import SCHEMA, verify


class BundleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.file = self.root / "data.bin"
        self.data = b"A\x00B\r\n"
        self.file.write_bytes(self.data)
        self.entry = {"path": "data.bin", "bytes": len(self.data),
                      "sha256": hashlib.sha256(self.data).hexdigest()}
        self.manifest = self.root / "manifest.json"
        self.write([self.entry])

    def write(self, rows):
        self.manifest.write_text(json.dumps({"schema": SCHEMA, "files": rows}), encoding="utf-8")

    def outcome(self, status, *codes):
        code, report = verify(self.root)
        self.assertEqual(code, status)
        self.assertEqual(report["ok"], code == 0)
        self.assertTrue(set(codes) <= {error["code"] for error in report["errors"]})
        return report

    def test_binary_exact_cli(self):
        run = subprocess.run([sys.executable, str(Path(__file__).with_name("verify_bundle.py")),
                              str(self.root)], capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout)["checked"], 1)

    def test_same_size_mutation_and_extra_file(self):
        self.file.write_bytes(b"a" * len(self.data))
        (self.root / "extra.txt").write_text("extra")
        self.outcome(1, "digest_mismatch", "file_unlisted")

    def test_missing_and_size_mismatch(self):
        self.file.write_bytes(b"")
        self.outcome(1, "size_mismatch")
        self.file.unlink()
        self.outcome(1, "file_missing")

    def test_duplicate_json_key_and_encoding(self):
        self.manifest.write_bytes(b'{"schema":1,"schema":2,"files":[]}')
        self.outcome(2, "manifest_invalid")
        self.manifest.write_bytes(b"\xff")
        self.outcome(2, "manifest_unreadable")

    def test_invalid_entry_and_empty_manifest(self):
        for field, value in (("bytes", True), ("bytes", -1), ("sha256", "F"*64),
                             ("unknown", 1), ("path", "manifest.json")):
            with self.subTest(field=field, value=value):
                self.write([{**self.entry, field: value}])
                self.outcome(2)
        self.write([])
        self.outcome(2, "manifest_shape")

    def test_portable_paths(self):
        for name in ("../x", "/x", "A\\B", "C:x", "x//b", "NUL", "Lpt9.txt",
                     "CON.log", "x.", "Manifest.json/x", "x/../b", "é"):
            with self.subTest(name=name):
                self.write([{**self.entry, "path": name}])
                self.outcome(2, "path_invalid")

    def test_duplicate_and_conflicting_paths(self):
        for paths, code in ((["a","a"], "path_duplicate"),
                            (["A/b","a/c"], "path_case_collision"),
                            (["a","a/b"], "path_conflict")):
            self.write([{**self.entry, "path": name} for name in paths])
            self.outcome(2, code)

    def test_manifest_and_payload_links(self):
        link = self.root / "linked"
        try:
            link.symlink_to(self.file)
        except OSError as error:
            self.skipTest(str(error))
        self.outcome(1, "symlink")
        self.manifest.unlink()
        self.manifest.symlink_to(self.file)
        self.outcome(2, "manifest_unreadable")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX FIFO")
    def test_special_manifest_and_member(self):
        os.mkfifo(self.root / "pipe")
        self.outcome(1, "non_regular")
        self.manifest.unlink()
        os.mkfifo(self.manifest)
        self.outcome(2, "manifest_unreadable")

    def test_large_file_and_determinism(self):
        data = self.data * 300000
        self.file.write_bytes(data)
        self.write([{**self.entry, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}])
        self.outcome(0)
        self.file.write_bytes(b"0")
        self.assertEqual(self.outcome(1), self.outcome(1))

    def test_directory_is_required(self):
        self.assertEqual(verify(self.file)[0], 2)
        self.assertEqual(verify(self.root / "absent")[0], 2)


if __name__ == "__main__":
    unittest.main()
