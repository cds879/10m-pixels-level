"""Offline integration checks. No installed game needed."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import install


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.save = self.root / install.GAME / "save"
        self.slot = self.save / "slot2"
        self.slot.mkdir(parents=True)
        (self.slot / "old").write_bytes(b"progress")
        self.other = self.save / "slot1"
        self.other.mkdir()
        (self.other / "keep").write_bytes(b"unchanged")
        self.backups = self.root / "backups"
        ctx = patch.object(install, "BACKUPS", self.backups)
        ctx.start()
        self.addCleanup(ctx.stop)

    def run_cli(self, *answers):
        args = ["install.py", "--game", str(self.root), "--save", str(self.save)]
        with patch.object(sys, "argv", args), patch("builtins.input", side_effect=answers), patch.object(install, "patch") as helper:
            install.main()
            return helper

    def test_cancel(self):
        self.run_cli("1", "2", "slot1").assert_not_called()
        self.assertTrue((self.slot / "old").exists())

    def test_repair_only(self):
        self.run_cli("2", "YES").assert_called_once()
        self.assertFalse(self.backups.exists())
        self.assertTrue((self.slot / "old").exists())

    def test_replace_restore(self):
        src = self.root / "src"
        src.mkdir()
        (src / "new").write_bytes(b"test")
        install.replace(self.slot, src, install.hashes(self.slot))
        self.assertTrue((self.slot / "new").exists())
        self.run_cli("4", "2", "1", "slot2").assert_not_called()
        self.assertEqual((self.slot / "old").read_bytes(), b"progress")
        self.assertEqual((self.other / "keep").read_bytes(), b"unchanged")

    def test_concurrent_change(self):
        before = install.hashes(self.slot)
        (self.slot / "old").write_bytes(b"cloud sync")
        with self.assertRaises(ValueError):
            install.replace(self.slot, self.other, before)
        self.assertEqual((self.slot / "old").read_bytes(), b"cloud sync")

    def test_full_map(self):
        target = self.root / "fresh"
        subprocess.run([sys.executable, install.HERE / "starfall.py", target], check=True)
        install.validate(target)
        (target / "region_12_12.dat").unlink()
        with self.assertRaises(ValueError):
            install.validate(target)


if __name__ == "__main__":
    unittest.main()
