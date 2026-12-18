import unittest
import json

from esa2q_scope import ARMS, WORLDS, assess, cases, experiment, prompt


def reply(text):
    return dict(text=text, terminated=True)


class ScopeTests(unittest.TestCase):
    def test_refusal_never_loads_held(self):
        def guarded(world, split):
            self.assertEqual(split, "dev")
            return cases(world, split)
        for value in ("unknown", *WORLDS):
            result = experiment("amber", lambda _: reply(value), guarded)
            self.assertEqual(result["decision"], "STOP_BEFORE_HELD")
            self.assertEqual(result["native_calls"], 14)

    def test_only_eligible_arm_runs(self):
        for world in WORLDS:
            answers = iter([v for q in cases(world, "dev")
                            for v in ("unknown", q["target"])] +
                           [q["target"] for q in cases(world, "held")])
            result = experiment(world, lambda _: reply(next(answers)))
            self.assertEqual(result["eligible"], ["grouped"])
            self.assertEqual(result["native_calls"], 21)
            self.assertEqual(json.loads(json.dumps(result)), result)
            self.assertTrue(all(r["arm"] == "grouped" for r in result["rows"][14:]))

    def test_pairs_and_scoring(self):
        for world in WORLDS:
            for split in ("dev", "held"):
                rows = list(cases(world, split))
                self.assertEqual(len(rows), 7)
                for q in rows:
                    self.assertEqual(assess(q, reply(q["target"])), "correct")
                    self.assertEqual(assess(q, dict(text=q["target"], terminated=False)), "invalid")
                    for arm in ARMS:
                        self.assertIn(q["site"], prompt(q, arm))
                self.assertEqual(assess(rows[2], reply(world)), "foreign_value")
                self.assertEqual(assess(rows[0], reply("unknown")), "false_unknown")
                self.assertEqual(assess(rows[-1], reply(world)), "missed_override")
