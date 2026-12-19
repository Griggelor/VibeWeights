import sys
import subprocess
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from pt01_inputs import WORLDS, prompts


class TestScope(unittest.TestCase):
    def test_blind_vs_scoped(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            subprocess.run([sys.executable, str(ROOT / "scripts/prepare_transfer_01.py"), str(root)], check=True)
            for family, worlds in WORLDS.items():
                rows = list(prompts(root, family, {w: "RULE-" + w for w in worlds}.get))
                self.assertEqual(len(rows), 36)
                for blind, scoped, both, reverse in zip(*[iter(rows)] * 4):
                    self.assertNotIn("RULE-", blind["prompt"])
                    self.assertEqual(scoped["prompt"].count("RULE-"), int(scoped["world"] in worlds))
                    self.assertEqual(both["prompt"].count("RULE-"), 2 if both["world"] else 0)
                    self.assertEqual(both["prompt"] == reverse["prompt"], not both["world"])
