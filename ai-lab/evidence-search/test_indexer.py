import tempfile
import unittest
from pathlib import Path
from indexer import search, sync


class IndexTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name, "docs")
        self.root.mkdir()
        self.db = self.root.parent / "search.db"
        self.doc = self.root / "runbook.md"

    def test_sync_lifecycle(self):
        self.doc.write_text("receipt required")
        self.assertEqual(sync(self.db, self.root)["added"], 1)
        self.assertEqual(sync(self.db, self.root)["unchanged"], 1)
        self.doc.write_text("tracking number")
        self.assertEqual(sync(self.db, self.root)["updated"], 1)
        self.assertFalse(search(self.db, "receipt"))
        self.assertEqual(search(self.db, "tracking")[0]["path"], "runbook.md")
        self.doc.unlink()
        self.assertEqual(sync(self.db, self.root)["removed"], 1)
        self.assertFalse(search(self.db, "tracking"))

    def test_failed_sync_rolls_back_earlier_edits(self):
        self.doc.write_text("original")
        sync(self.db, self.root)
        self.doc.write_text("replacement")
        (self.root / "z.txt").write_bytes(bytes([255]))
        with self.assertRaises(UnicodeDecodeError):
            sync(self.db, self.root)
        self.assertTrue(search(self.db, "original"))
        self.assertFalse(search(self.db, "replacement"))

    def test_line_range_and_literal_input(self):
        self.doc.write_text("\n" * 24 + "resolve overdue shipment\n")
        sync(self.db, self.root)
        hit = search(self.db, 'shipment" OR (', 1)[0]
        self.assertEqual((hit["first_line"], hit["last_line"]), (25, 25))
        self.assertIn("[shipment]", hit["excerpt"])

    def test_folder_guard(self):
        self.doc.write_text("original")
        sync(self.db, self.root)
        with self.assertRaises(ValueError):
            sync(self.db, self.root.parent)
        self.assertTrue(search(self.db, "original"))
