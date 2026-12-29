import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from repolens import audit


class Scanner(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / "ReadMe.MD"

    def matches(self):
        return {r["check"] for r in audit(self.root) if r["found"]}

    def test_empty(self):
        self.assertTrue(all(r["action"] for r in audit(self.root)))

    def test_blank(self):
        self.file.write_text("   ")
        self.assertFalse(self.matches())

    def test_spanish(self):
        self.file.write_text("# Instalación\n## Uso\n### Pruebas")
        self.assertEqual(self.matches(), {"readme", "setup", "usage", "tests"})

    def test_example(self):
        self.file.write_text("~~~md\n## Usage\n~~~\n## Testing")
        self.assertEqual(self.matches(), {"readme", "tests"})

    def test_link(self):
        self.file.symlink_to("other")
        (self.root / "other").write_text("# Installation")
        self.assertFalse(self.matches())

    def test_subfolder(self):
        folder = self.root / ".github"
        folder.mkdir()
        (folder / "SECURITY.md").write_text("Private reports")
        self.assertEqual(self.matches(), {"security"})

    def test_bad_target(self):
        with self.assertRaises(ValueError):
            audit(self.file)
