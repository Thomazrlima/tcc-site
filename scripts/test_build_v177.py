import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

MODULE = Path(__file__).with_name("build-v177.py")
spec = importlib.util.spec_from_file_location("build_v177", MODULE)
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

class BuildTests(unittest.TestCase):
    def fixture(self, p, name="dist/index.html", extra=None):
        data = b"<!doctype html>verified fixture"
        manifest = {"format":1, "release":b.RELEASE, "site_commit":b.SITE_COMMIT,
                    "file_count":1,"total_bytes":len(data),
                    "files":[{"path":name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}]}
        raw = json.dumps(manifest).encode()
        archive = p / "fixture.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr(name, data)
            z.writestr(b.MANIFEST, raw)
            if extra is not None:
                z.writestr(extra, b"wrong")
        return archive, data, (b.sha256(archive), hashlib.sha256(raw).hexdigest(), 1, len(data))
    def test_exact_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            z, data, args = self.fixture(p)
            out = p / "out"
            out.mkdir()
            b.extract_verified(z, out, *args)
            self.assertEqual((out / "dist/index.html").read_bytes(), data)
    def test_reject_wrong_archive_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            z, _, args = self.fixture(p)
            with self.assertRaisesRegex(ValueError, "Archive SHA-256"):
                b.extract_verified(z, p / "out", "0" * 64, *args[1:])
    def test_reject_extra_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            z, _, args = self.fixture(p, extra="dist/secret.txt")
            with self.assertRaisesRegex(ValueError, "file set"):
                b.extract_verified(z, p / "out", *args)
    def test_reject_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            z, _, args = self.fixture(p, name="dist/../escape")
            with self.assertRaisesRegex(ValueError, "Invalid archive member"):
                b.extract_verified(z, p / "out", *args)
            self.assertFalse((p / "escape").exists())
    def test_missing_archive(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                b.discover_archive(Path(d) / "missing.zip")
if __name__ == "__main__":
    unittest.main()
