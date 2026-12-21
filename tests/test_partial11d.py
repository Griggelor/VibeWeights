"""Checks on transfer eligibility, loss of a source, and honest fallback."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

from vibeweights.school10 import digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
try:
    import trial_partial11d as partial
    import trial_revision11d as revision
    import trial_rates07 as net
finally:
    sys.path.pop(0)


def report(name):
    path = ROOT/"docs/evidence/pt11"/(name+"11d.json")
    return json.loads(path.read_text(encoding="utf-8"))


class TransferTests(unittest.TestCase):
    def test_ambiguous_constant_missing_and_inverse(self):
        groups = [dict(a=[0]*8, b=[0]*8) for _ in range(3)]
        self.assertIsNone(partial.detect(groups))
        groups[2] = dict(a=[0,1]*4, b=[1,0]*4)
        self.assertEqual(partial.detect(groups), (2, True))
        groups[0] = dict(a=[0,1]*4, b=[0,1]*4)
        self.assertIsNone(partial.detect(groups))
        groups[0]["a"][0] = None
        with self.assertRaises(ValueError):
            partial.detect(groups)

    def test_probes_do_not_prove_transfer(self):
        for world in ("near", "far"):
            samples = partial.probes(721)
            labels = [{o:[partial.teach(world,o,x) for x in group] for o in ("a","b")}
                      for group in samples]
            rel = partial.detect(labels)
            self.assertEqual(rel, (2, world=="far"))
            self.assertTrue(partial.counterexample(samples, labels, rel))

    def test_retract_and_reconfirm(self):
        base = net.initial(1319)
        base["heads"]["switch"] = [1., 0., 0., 0., .1]
        stamp = digest(base)
        args = base, 1319, "far"
        original = revision.calibrate(*args)
        saved = original[2]
        self.assertEqual(original, revision.calibrate(*args, resume=saved))
        removed = revision.calibrate(*args, True, saved)
        self.assertIsNone(removed[1])
        self.assertEqual(removed, revision.calibrate(*args, True))
        self.assertNotEqual(original[3], removed[3])
        self.assertEqual(stamp, digest(base))
        with self.assertRaises(ValueError):
            revision.calibrate(base, 1319, "near", resume=saved)
        with self.assertRaises(ValueError):
            revision.calibrate(*args, resume=(saved[0]+" ", saved[1]))

    def test_fallback_is_the_free_arm(self):
        d5 = report("partial")
        self.assertEqual(partial.aggregate(d5["worlds"]), d5)
        self.assertFalse(d5["decision"]["strict_repeat_pass"])
        for rows in d5["worlds"].values():
            row, = [r for r in rows if r["relation"] is None]
            self.assertEqual(row["seed"], 729)
            self.assertEqual(row["audit"]["joint"], [0,0])
        row["selections"]["free"] = "different"
        with self.assertRaisesRegex(ValueError, "fallback"):
            partial.decision(d5["worlds"])

    def test_recheck_results_and_reject_stale_control(self):
        d6 = report("revision")
        self.assertEqual(d6["parent"], digest(report("partial")))
        worlds = d6["worlds"]
        self.assertEqual(revision.decision(worlds), d6["decision"])
        self.assertFalse(d6["decision"]["general_pass"])
        for field in ("exact_replay", "stale_changes", "audit", "stories"):
            altered = deepcopy(worlds)
            row = altered["far"]["rows"][0]
            if field == "audit":
                row["audit"]["joint"][1] += 1
                self.assertFalse(revision.decision(altered)["verified"])
                continue
            if field == "stories":
                altered["far"]["stories"]["free"]["selective"]["wrong"] += 1
            else:
                row[field] = False if field=="exact_replay" else row[field]^1
            with self.subTest(field=field), self.assertRaises(ValueError):
                revision.decision(altered)
