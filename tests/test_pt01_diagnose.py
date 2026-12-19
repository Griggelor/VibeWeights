from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
from pt01_diagnose import design, granite_design


class DiagnosticInputs(unittest.TestCase):
    def test_factorial(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)/"data"
            subprocess.run([sys.executable, str(ROOT/"scripts/prepare_transfer_01.py"), str(folder)],
                           check=True)
            for p in folder.iterdir():
                if p.name not in ("practice-questions.json", "development-questions.json",
                                  "development-controls.json"):
                    p.unlink()
            rows = design(folder)
            self.assertEqual(len(rows), 40)
            for start in range(0, 32, 4):
                a, b, c, d = rows[start:start+4]
                self.assertEqual(a["prompt"].replace(a["key"], a["dev"]), b["prompt"])
                self.assertEqual(c["prompt"].replace(c["key"], c["dev"]), d["prompt"])
                self.assertEqual(len({r["key"] for r in (a, b, c, d)}), 1)
            self.assertEqual(sum(r["group"] == "anchor" for r in rows), 2)
            self.assertEqual(sum(r["group"] == "control" for r in rows), 6)

    def test_reference(self):
        rows = granite_design()
        self.assertEqual(len({r["prompt"] for r in rows}), 56)
        self.assertEqual(len(rows), 72)
        self.assertTrue(all(set(r) == {"prompt", "family", "group", "key"} for r in rows))
