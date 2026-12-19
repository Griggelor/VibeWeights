import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from scope_readout_02 import FAMILIES, WORLDS, law, prompts, experiment


class TestReadout(unittest.TestCase):
    def test_crossed_worlds_and_isolation(self):
        for family in FAMILIES:
            records = {w: law(family, w) for w in WORLDS}
            rows = list(prompts(family, records.get))
            self.assertEqual(len(rows), 27)
            x, y = FAMILIES[family][3]
            self.assertEqual([r["target"] for r in rows[:12:3]], [x, y, y, x])
            for blind, mixed, scoped in zip(rows[::3], rows[1::3], rows[2::3]):
                self.assertEqual(blind["evidence"], [])
                self.assertEqual(mixed["evidence"], list(records.values()) if mixed["world"] else [])
                self.assertEqual(scoped["evidence"], [records[scoped["world"]]]
                                 if scoped["world"] in records else [])
                self.assertEqual(scoped["target"], blind["target"])

    def test_no_reward_for_always_unknown_or_truncation(self):
        for family in FAMILIES:
            lookup = {w: law(family, w) for w in WORLDS}.get
            for terminated in (True, False):
                r = experiment(family, lookup, lambda _: dict(text="Unknown", terminated=terminated))
                self.assertEqual(r["native_calls"], 22)
                for scores in r["totals"].values():
                    self.assertEqual(scores, [0, 3 if terminated else 0])
