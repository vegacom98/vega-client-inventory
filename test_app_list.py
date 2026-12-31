import json
import os
import random
import tempfile
import unittest
from pathlib import Path

from inventory import read_app_list, scan


class AppListTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ids = self.root / "profiles.txt"
        self.lib = self.root / "apps"
        (self.lib / "common" / "Example Game").mkdir(parents=True)
        (self.lib / "common" / "Example Game" / "play.exe").write_bytes(b"fixture")
        sample = Path(__file__).parent / "examples" / "appmanifest_101.acf"
        (self.lib / sample.name).write_bytes(sample.read_bytes())

    def test_alias_is_not_a_duplicate_installation(self):
        self.assertEqual(scan([self.lib, self.lib / ".." / "apps"], "pc")["games"]["101"]["status"],
                         "installed")

    def test_public_example(self):
        ids = read_app_list(Path(__file__).parent / "examples" / "apps.txt")
        self.assertEqual(scan([self.lib], "pc", ids)["games"]["202"]["status"], "missing")

    def test_bom_comments_and_duplicates(self):
        self.ids.write_bytes(b"\xef\xbb\xbf# profile\r\n202 # second\r\n101\n202")
        self.assertEqual(read_app_list(self.ids), ["202", "101"])

    def test_empty_or_invalid_must_not_select_everything(self):
        for text in ("", "# blank", "101\n0", "9 10", "0020", "-1", "9" * 11):
            self.ids.write_text(text)
            with self.assertRaises(ValueError):
                read_app_list(self.ids)

    def test_generated_requests_and_missing_libraries(self):
        seed = int(os.environ.get("VEGA_SEED", "1234"))
        rng = random.Random(seed)
        for iteration in range(32):
            with self.subTest(seed=seed, iteration=iteration):
                requested = [str(rng.randrange(200, 300)) for _ in range(24)]
                self.ids.write_text("\n".join(requested))
                libs = [self.lib] + ([self.root / "closed"] if iteration % 2 else [])
                result = scan(libs, "pc", read_app_list(self.ids))
                expected = "unknown" if iteration % 2 else "missing"
                self.assertEqual(set(result["games"]), set(requested))
                self.assertTrue(all(g["status"] == expected for g in result["games"].values()))
                self.assertNotIn(self.root.name, json.dumps(result))
