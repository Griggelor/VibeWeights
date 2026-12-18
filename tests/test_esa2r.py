import unittest
from esa2r_scope import ARMS, PREFIX, RULE, WORLDS, cases, experiment, prompt


class Factorial(unittest.TestCase):
    def test_isolation(self):
        for world in WORLDS:
            for split in ("dev", "held"):
                for q in cases(world, split):
                    a, b, c, d = [prompt(q, arm) for arm in ARMS]
                    self.assertEqual(len({a,b,c,d}), 4)
                    self.assertEqual(b.replace(RULE, ""), a)
                    self.assertEqual((c,d), (a+PREFIX,b+PREFIX))
                    for arm in ARMS:
                        self.assertEqual(prompt(q, arm), prompt(dict(q, target="secret"), arm))

    def test_stop(self):
        def guarded(w, split):
            self.assertEqual(split, "dev")
            return cases(w, split)
        r = experiment("amber", lambda _: dict(text="Unknown", terminated=True), guarded)
        self.assertEqual(r["decision"], "STOP_BEFORE_HELD")
        self.assertEqual(r["native_calls"], 28)

    def test_single_survivor(self):
        for w in WORLDS:
            targets = iter([q["target"] for q in cases(w,"dev") for _ in ARMS] +
                           [q["target"] for q in cases(w,"held")])
            def respond(p):
                return dict(text=next(targets), terminated=RULE in p and p.endswith(PREFIX))
            r = experiment(w, respond)
            self.assertEqual(r["eligible"], ["both"])
            self.assertEqual(r["native_calls"], 35)
            self.assertEqual(r["rows"][0]["outcome"], "truncated")
            self.assertTrue(all(x["arm"] == "both" for x in r["rows"][28:]))
