"""Release smoke test. No import from the checkout in the child."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class PackageTest(unittest.TestCase):
    def test_opposing_worlds(self):
        import json
        actual = subprocess.check_output([sys.executable, str(ROOT / "scripts/counterfactual04.py")],
                                         timeout=90)
        saved = ROOT / "docs/evidence/pt04/counterfactual.json"
        self.assertEqual(json.loads(actual), json.loads(saved.read_bytes()))

    def test_portable(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "VibeWeights-PT04.zip"
            subprocess.run([sys.executable, str(ROOT / "scripts/build_classroom.py"), str(archive)],
                           check=True, cwd=tmp)
            with ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                self.assertIn("START.txt", z.namelist())

            def run(args, lines):
                result = subprocess.run([sys.executable, "-I", "-S", "-X", "utf8", str(archive), *args],
                                        input="\n".join(lines + ["Ende", ""]), cwd=tmp, encoding="utf-8",
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True)
                return result.stdout.splitlines()

            q = "Wohin geht Paket Mira in Nord?"
            self.assertEqual(run(["--save", "a.json"], [
                "In Nord trägt Paket Mira das Zeichen Stern.", "Ja",
                "In Nord gehen Pakete mit Stern nach Berlin.", "Ja", q])[-1], "Berlin")
            self.assertEqual(run(["--resume", "a.json", "--save", "b.json"], [
                "Korrektur: In Nord gehen Pakete mit Stern nach Köln.", "Ja", q,
                "Vergiss das Ziel für Stern in Nord.", "Ja", q])[-4::3], ["Köln", "Unbekannt."])
            self.assertEqual(run(["--model", "a.json"], [q, "Wohin geht Paket Mira in Süd?"]),
                             ["Berlin", "Unbekannt."])
            self.assertEqual(run(["--model", "b.json"], [q]), ["Unbekannt."])
