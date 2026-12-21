"""Cross-module tests of provenance, restart, and paired scoring."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

from vibeweights.joint11d import decision
from vibeweights.school10 import digest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
try:
    import lesson11d as classroom
    import trial_joint11d as trial
    import trial_rates07 as net
finally:
    sys.path.pop(0)


class JointTests(unittest.TestCase):
    def setUp(self):
        self.base = net.initial(1319)
        self.base["heads"]["switch"] = [1., 0., 0., 0., .1]
        self.groups = classroom.pools(1319)

    def test_intervention_and_replay(self):
        stamp = digest(self.base)
        args = self.base, 1319, "near"
        clean, solo = [classroom.course(*args, m, self.groups) for m in ("gated", "solo")]
        states, audit = classroom.repair(*args, self.groups, clean, solo)
        self.assertEqual(stamp, digest(self.base))
        self.assertEqual(states["solo_fault"]["b"], classroom.read(self.base, "near", solo, 24)["b"])
        self.assertTrue(audit["exact_withdrawal"] and audit["exact_correction"])
        self.assertEqual(len(audit["checks"]), 10)

    def test_no_reuse_across_courses(self):
        args = self.base, 1319, "far", "gated", self.groups
        result = classroom.course(*args)
        resume = result["saved"][8]
        altered = deepcopy(self.base)
        altered["shared"][0][0] += .1
        for i, other in enumerate((altered, 1320, "near", "solo", classroom.pools(1))):
            with self.subTest(field=i), self.assertRaises(ValueError):
                classroom.course(*args[:i], other, *args[i+1:], resume=resume)
        with self.assertRaises(ValueError):
            classroom.course(*args, at=1, fault="flip", resume=resume)
        result["events"][0]["a"]["labels"][0] ^= 1
        with self.assertRaises(ValueError):
            classroom.read(self.base, "far", result, 24)

    def test_report_and_controls(self):
        data = json.loads((ROOT/"docs/evidence/pt11/joint11d.json").read_text(encoding="utf-8"))
        self.assertEqual(data["parent"], trial.parent())
        self.assertEqual(decision(data), data["decision"])
        self.assertFalse(data["decision"]["bilateral_pass"])
        for mutation in ("duplicate", "missing", "routing", "old", "fault", "story"):
            changed = deepcopy(data)
            group = changed["worlds"]["near"]
            row = group["rows"][0]
            if mutation == "duplicate":
                row["seed"] += 1
            elif mutation == "missing":
                del row["scores"]["linear_gated@fresh"]
            elif mutation == "routing":
                row["repair"]["checks"]["wrong_owner"] = False
            elif mutation == "old":
                row["old"]["same_before"][0][1] = 1
            elif mutation == "fault":
                row["repair"]["changes"]["solo_fault"]["parameters"]["b"] = True
            else:
                group["stories"]["gated"]["selective"]["wrong"] += 1
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                decision(changed)
