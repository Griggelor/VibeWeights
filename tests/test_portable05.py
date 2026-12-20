"""Persistence tests for the entry point, using a fresh temporary directory."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "scripts/portable05.py"
SPEC = importlib.util.spec_from_file_location("portable05", ENTRY)
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)


class Portable(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="Ä Prüfung ")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)

    def test_lock_survives_competing_process_and_releases(self):
        code = ("import sys,runpy; sys.path.insert(0,sys.argv[1]); "
                "p=runpy.run_path(sys.argv[2]); "
                "ctx=p['locked'](p['Path'](sys.argv[3])); ctx.__enter__()")
        args = [sys.executable, "-I", "-S", "-X", "utf8", "-c", code,
                str(ROOT / "src"), str(ENTRY), str(self.home)]
        with app.locked(self.home):
            result = subprocess.run(args, capture_output=True, timeout=30)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"belegt", result.stderr)
        subprocess.run(args, check=True, timeout=30)

    def test_reject_broken_file_and_rollback_failed_save(self):
        with app.locked(self.home) as path:
            chat = app.session(path)
            app.teach(chat, app.FACTS[0])
            saved = path.read_bytes()
            self.assertEqual(chat.model.dumps(), saved)
            with patch.object(app.os, "replace", side_effect=OSError("test")):
                with self.assertRaises(OSError):
                    app.teach(chat, app.FACTS[1])
            self.assertEqual(path.read_bytes(), saved)
            self.assertEqual(chat.model.dumps(), saved)
            self.assertFalse(list(self.home.glob(".pt05-*")))
            path.write_bytes(b"broken")
            with self.assertRaises(ValueError):
                app.session(path)
            self.assertEqual(path.read_bytes(), b"broken")

    def test_demo_guidance(self):
        chat = app.Classroom()
        for line in app.FACTS:
            app.teach(chat, line)
        for target, expected in (("Köln", "Dresden"), ("Bonn", "Bremen")):
            app.teach(chat, app.EXAMPLE.replace("Mainz", target))
            self.assertEqual(chat.reply(app.QUESTION), expected)

    def test_selftest_leaves_no_user_model(self):
        with patch.object(app, "HOME", self.home):
            app.self_test()
        self.assertEqual(list(self.home.iterdir()), [])
