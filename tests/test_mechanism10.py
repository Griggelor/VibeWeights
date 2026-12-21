import unittest
from itertools import product

from vibeweights.mechanism10 import (CASES, Hardware, OPS, Wiring, choose_case,
                                     read_sources, run_session, validate_reports, wirings)


class MechanismTests(unittest.TestCase):
    def test_enumeration_and_independent_source(self):
        models = wirings()
        self.assertEqual(len(models), 27)
        self.assertEqual(len(set(models)), 27)
        for m in models:
            h = Hardware("a", 7, m.k, m.inner, m.outer)
            self.assertEqual([m.output(c) for c in CASES], [h.output(c) for c in CASES])
            for field in ("k", "inner", "outer"):
                self.assertEqual(validate_reports(read_sources(h, field), field, "a", 7), (getattr(m, field), "ok"))

    def test_identical_behavior_retains_distinct_wirings(self):
        a, b = Wiring(0, "XOR", "XOR"), Wiring(1, "XOR", "XOR")
        self.assertNotEqual(a, b)
        self.assertEqual([a.output(c) for c in CASES], [b.output(c) for c in CASES])
        h = Hardware("x", 1, a.k, a.inner, a.outer)
        r = run_session((0, 0, 1), h.output, lambda c: read_sources(h, c), "x", 1, 5, "adaptive")
        self.assertEqual(r["status"], "supported")
        self.assertIn(a, r["survivors"])
        self.assertIn(b, r["survivors"])

    def test_sources_fail_closed(self):
        h = Hardware("x", 2, 0, "AND", "OR")
        a, b = read_sources(h, "inner")
        for reports, status in ((None, "missing"), ([a], "missing"), ([a, a], "conflict"),
                                ([a, b, b], "conflict"), ([a, {**b, "world": "y"}], "conflict"),
                                ([a, {**b, "revision": 1}], "conflict"),
                                ([a, {**b, "value": "XOR"}], "conflict"),
                                ([a, {**b, "component": "outer"}], "conflict"),
                                ([a, {**b, "origin": "untrusted"}], "conflict"),
                                ([a, {**b, "value": "BAD"}], "conflict")):
            self.assertEqual(validate_reports(reports, "inner", "x", 2)[1], status)

    def test_invalid_source_stops_session(self):
        # Force source requests by omitting ordinary queries.
        for wiring, target in product(wirings(), CASES):
            h = Hardware("x", 1, wiring.k, wiring.inner, wiring.outer)
            r = run_session(target, h.output, lambda _: None, "x", 1, 0, "adaptive")
            if r["status"] == "missing":
                self.assertIsNone(r["answer"])
                break
        else:
            self.fail("no ambiguous scenario")

    def test_target_excluded_and_missing_information_specific(self):
        for target in CASES:
            for w in wirings():
                h = Hardware("w",1,w.k,w.inner,w.outer)
                seen = []
                def observe(case):
                    self.assertNotEqual(case,target)
                    self.assertNotIn(case,seen)
                    seen.append(case)
                    return h.output(case)
                result = run_session(target,observe,self.fail,"w",1,2,"none")
                if result["answer"] is None:
                    self.assertEqual(result["status"],"unidentifiable")
                    self.assertTrue(result["missing_components"])
                    self.assertEqual({m.output(target) for m in result["survivors"]},{0,1})
                else:
                    self.assertEqual(result["answer"],h.output(target))
                seen.clear()
                requested = []
                def source(component):
                    self.assertNotIn(component,requested)
                    requested.append(component)
                    return read_sources(h,component)
                result = run_session(target,observe,source,"w",1,2,"adaptive")
                self.assertEqual(result["answer"],h.output(target))
                self.assertLessEqual(len(requested),3)
                self.assertLessEqual(len(seen),4)

    def test_selector_lexical(self):
        self.assertEqual(choose_case(wirings(), reversed(CASES)), choose_case(wirings(), CASES))


if __name__ == "__main__":
    unittest.main()
