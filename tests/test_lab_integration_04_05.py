"""Cross-check separately developed protocols on the combined research tree."""
import hashlib
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_lab04 import load, PARENT
from lab03_transfer import score
from lab04_scope import questions
from room_intervention_05 import experiment, ROOMS, observation
from anchor_control_03 import SUMS, SUFFIXES
from scope_readout_02 import FAMILIES, prompts, law, WORLDS


class CombinedProtocol(unittest.TestCase):
    def test_scoring_agreement(self):
        for world in ("positive", "negative"):
            snapshot = {w: observation(world, w) for w in ROOMS}
            for end in (True, False):
                for answer in ("Unknown", "rule\nFinal: 5", "rule\nFinal: 11",
                               "reason\nFinal: Unknown", "Final: 5\nFinal: 11", "5."):
                    rows = experiment(world, snapshot, lambda _: dict(text=answer, terminated=end))["rows"]
                    for x in rows:
                        original = score(x["answer"], x["target"], "explain")
                        self.assertEqual(x["strict"], original["format_ok"] and original["outcome"] == "correct")
            before = list(questions(world, "fresh"))
            self.assertTrue(all("In room E " not in x[2] and "In room F " not in x[2] for x in before))

    def test_control_identity(self):
        a, b, goal = SUMS[0]
        text = f"Write the sum of {a} and {b} as a digit." + SUFFIXES["original"]
        for family in FAMILIES:
            lookup = {world: law(family, world) for world in WORLDS}.get
            anchors = [(x["prompt"], x["target"]) for x in prompts(family, lookup)
                       if x["case"] == "anchor-sum"]
            self.assertEqual(anchors, [(text, goal)] * 3)

    def test_changed_report_rejected(self):
        data = dict(contract="test", training_steps=0, source=dict(state_sha256=PARENT),
                    admission=False, native_calls=1)
        raw = json.dumps(data).encode()
        receipt = dict(native_calls=1, admission=False, status="COLD_EXACT",
                       native_outputs_regenerated=True, report_sha256=hashlib.sha256(raw).hexdigest())
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for suffix in (b"", b" "):
                with ZipFile(root / "test.zip", "w") as archive:
                    archive.writestr("report.json", raw + suffix)
                    archive.writestr("cold.json", json.dumps(receipt))
                if suffix:
                    with self.assertRaises(ValueError):
                        load(root, "test", "test", 1)
                else:
                    self.assertEqual(load(root, "test", "test", 1), data)
