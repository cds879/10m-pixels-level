"""Standard-library checks. Run with python -m unittest -v."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import Starfall as app


class TestInstaller(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.save = self.base / "save"
        self.save.mkdir()
        self.backups = self.base / "backups"
        ctx = patch.multiple(app, SAVE=self.save, BACKUPS=self.backups)
        ctx.start()
        self.addCleanup(ctx.stop)

    def test_map_only(self):
        with patch("builtins.input", side_effect=["1", "3", "n"]):
            app.main()
        self.assertEqual(app.files(self.save / "slot3"), app.source_files())
        self.assertEqual(len(app.source_files()), 227)
        self.assertFalse(self.backups.exists())

    def test_cancel_and_backup(self):
        slot = self.save / "slot1"
        slot.mkdir()
        (slot / "old.dat").write_bytes(b"keep me")
        before = app.files(slot)
        with patch("builtins.input", return_value=""):
            self.assertFalse(app.install("1"))
        self.assertEqual(app.files(slot), before)
        with patch("builtins.input", return_value="RESET"):
            self.assertTrue(app.install("1"))
        self.assertEqual(app.files(next(self.backups.glob("*/slot1"))), before)
        self.assertEqual(app.files(slot), app.source_files())

    def test_unknown_build(self):
        path = self.base / app.DLL
        path.write_bytes(b"unsupported")
        for restoring in (False, True):
            with self.assertRaises(ValueError):
                app.patch(path, restoring)
        self.assertEqual(path.read_bytes(), b"unsupported")

    def test_bad_slot(self):
        with self.assertRaises(ValueError):
            app.install("../slot1")

    def test_delta_integrity(self):
        self.assertEqual(app.digest((app.ROOT / "starfall.delta").read_bytes()), app.DELTA)
