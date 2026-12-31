import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from demo import demo
from inventory import app_state, scan, steam_state


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.acf = self.root / "appmanifest_101.acf"
        self.data = (Path(__file__).parent / "examples" / self.acf.name).read_text()
        self.exe = self.root / "common" / "Example Game" / "main.exe"
        self.exe.parent.mkdir(parents=True)
        self.exe.write_bytes(b"test")
        self.acf.write_text(self.data)

    def row(self):
        return scan([self.root], "desk-a", ["101"])["games"]["101"]

    def test_demo(self):
        results = demo()["games"]
        self.assertEqual(results["101"], {"status": "installed", "build": "402"})
        self.assertEqual(results["202"]["status"], "missing")

    def test_unavailable_is_unknown(self):
        r = scan([self.root / "gone"], "desk-b", ["101"])
        self.assertEqual(r["games"]["101"]["status"], "unknown")
        self.assertEqual(r["unavailableLibraries"], 1)

    def test_duplicate_libraries(self):
        other = self.root / "other"
        other.mkdir()
        (other / self.acf.name).write_text(self.data)
        self.assertEqual(scan([self.root, other], "a")["games"]["101"]["reason"], "duplicate")

    def test_ignores_identifiers(self):
        self.acf.write_text(self.data.replace('"appid"', '"LastOwner" "Sensitive" "appid"'))
        output = json.dumps(scan([self.root], "a"))
        for token in ("Sensitive", "LastOwner", "Example Game", self.root.name):
            self.assertNotIn(token, output)

    def test_unknown_channel_and_id(self):
        for val, replacement in [('public', 'private-branch'), ('101', '103')]:
            self.acf.write_text(self.data.replace(val, replacement))
            self.assertEqual(self.row()["status"], "unknown")

    def test_incomplete_or_duplicate(self):
        for data in (self.data[:-3], self.data + "}", self.data.replace('"appid"', '"appid" "101" "AppID"')):
            with self.assertRaises(ValueError):
                app_state(data)

    def test_unsafe_install_dir(self):
        for name in ("..", "../outside", "x/y", "x:y"):
            self.acf.write_text(self.data.replace("Example Game", name))
            self.assertEqual(self.row()["status"], "unknown")

    def test_update_and_ambiguous_states(self):
        for flags in (2, 6, 1048580, 2097156, 4194308):
            self.assertEqual(steam_state(flags), "update")
        for flags in (0, 1, 5, 512, 131076, 2**40):
            self.assertEqual(steam_state(flags), "unknown")

    def test_missing_executable(self):
        self.exe.rename(self.exe.with_name("setup.exe"))
        self.assertEqual(self.row()["status"], "unknown")

    def test_manifest_changes_while_reading(self):
        with patch("inventory.bounded_read", side_effect=[self.data.encode(), b"changed"]):
            self.assertEqual(self.row()["reason"], "changed")

    def test_disallow_personal_path_as_alias(self):
        with self.assertRaises(ValueError):
            scan([self.root], "/home/example")

    def test_link_does_not_count_as_installation(self):
        self.exe.unlink()
        try:
            self.exe.symlink_to(self.acf)
        except OSError:
            self.skipTest("symlinks are not available")
        self.assertEqual(self.row()["status"], "unknown")


if __name__ == "__main__":
    unittest.main()
