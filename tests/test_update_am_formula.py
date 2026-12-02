import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("update_am_formula", ROOT / "scripts" / "update_am_formula.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UpdateAmFormulaTest(unittest.TestCase):
    def test_both_architectures_and_installation_body(self):
        source = (ROOT / "Formula" / "am.rb").read_text()
        rendered = MODULE.update_formula(
            source, "v1.2.3", "example/project", {"arm64": "a" * 64, "amd64": "b" * 64},
        )
        self.assertNotIn('  version ', rendered)
        for architecture, digest in (("arm64", "a"), ("amd64", "b")):
            self.assertIn("/v1.2.3/am_darwin_{}.tar.gz".format(architecture), rendered)
            self.assertIn('sha256 "' + digest * 64 + '"', rendered)
        self.assertEqual(source.split("  def install", 1)[1], rendered.split("  def install", 1)[1])

    def test_custom_url_keeps_explicit_version(self):
        source = (ROOT / "Formula" / "am.rb").read_text()
        rendered = MODULE.update_formula(
            source, "1.2.3", "example/project", {"arm64": "a" * 64, "amd64": "b" * 64},
            "http://127.0.0.1:8080",
        )
        self.assertIn('version "1.2.3"', rendered)
        self.assertIn("http://127.0.0.1:8080/am_darwin_arm64.tar.gz", rendered)

    def test_rejects_ruby_interpolation_in_url(self):
        source = (ROOT / "Formula" / "am.rb").read_text()
        with self.assertRaises(ValueError):
            MODULE.update_formula(
                source, "1.2.3", "example/project", {"arm64": "a" * 64, "amd64": "b" * 64},
                'https://example.test/#{system("false")}',
            )

    def test_rejects_missing_checksum(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "checksums.txt").write_text("a" * 64 + "  am_darwin_arm64.tar.gz\n")
            with self.assertRaisesRegex(ValueError, "missing checksum"):
                MODULE.read_checksums(directory)

    def test_rejects_corrupt_artifact(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            checksums = []
            for architecture in MODULE.ARCHITECTURES:
                filename = MODULE.archive_name(architecture)
                content = architecture.encode()
                (directory / filename).write_bytes(content)
                checksums.append(hashlib.sha256(content).hexdigest() + "  " + filename)
            (directory / "checksums.txt").write_text("\n".join(checksums) + "\n")
            self.assertEqual(len(MODULE.read_checksums(directory)), 2)
            (directory / MODULE.archive_name("arm64")).write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                MODULE.read_checksums(directory)

    def test_rejects_duplicate_checksum_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            line = "a" * 64 + "  am_darwin_arm64.tar.gz\n"
            (directory / "checksums.txt").write_text(line * 2)
            with self.assertRaisesRegex(ValueError, "duplicate checksum"):
                MODULE.read_checksums(directory)


if __name__ == "__main__":
    unittest.main()
