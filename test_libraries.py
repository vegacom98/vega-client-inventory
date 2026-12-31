import json
import tempfile
import unittest
from pathlib import Path

from inventory import indexed_libraries, scan


class IndexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.index = self.folder / "libraryfolders.vdf"
        self.path = json.dumps(str(self.folder), ensure_ascii=False)

    def parse(self, body):
        self.index.write_text('"libraryfolders" { ' + body + ' }', encoding="utf-8")
        return indexed_libraries(self.index)

    def test_old_and_new_paths_coalesce(self):
        rows = self.parse('"0" { "path" ' + self.path + ' "apps" { "101" "1024" } } '
                          '"1" ' + self.path + ' "metadata" "skip"')
        self.assertEqual(rows, [self.folder / "steamapps"])

    def test_unavailable_indexed_library(self):
        result = scan(self.parse('"1" ' + self.path), "desk", ["101"])
        self.assertEqual(result["games"]["101"]["status"], "unknown")
        self.assertNotIn(str(self.folder), json.dumps(result))

    def test_reject_ambiguous_paths_and_empty_index(self):
        for text in ('"0" "../Steam"', '"1" { "label" "demo" }', '"1" "//server/share"', ''):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.parse(text)

    def test_multiple_local_libraries(self):
        another = self.folder / "a b"
        entries = self.parse('"1" ' + self.path + ' "2" ' +
                             json.dumps(str(another), ensure_ascii=False))
        self.assertEqual(entries[1], another / "steamapps")
        self.assertEqual(len(entries), 2)
