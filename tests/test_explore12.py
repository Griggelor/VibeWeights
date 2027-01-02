"""Independent examples for discovery, delayed judgements and archive replay."""
import hashlib
import itertools
import json
import random
import unittest

from vibeweights.explore12 import Archive, distinguish, explore, infer, rank, seed, select


def checksum(raw):
    return hashlib.sha256(raw).hexdigest()


class DiscoveryTests(unittest.TestCase):
    def test_select_does_not_fit_or_resolve_ties_by_order(self):
        bank = seed()
        for candidates in (bank, bank[::-1]):
            for cues in (
                [(("0", "0"), "0"), (("2", "2"), "4")],
                [(("a", "aa"), "aaa"), (("b", "b"), "bb")],
                [(("3", "2"), "5"), (("6", "1"), "16")],
                [(("3", "2"), "5"), (("6", "1"), "")],
            ):
                self.assertIsNone(select(candidates, cues))
        self.assertEqual(bank, seed())
        with self.assertRaises(ValueError):
            select(bank, [(("1", "3"), "4"), (["1", "3"], "4")])

    def test_discovery_to_detached_inference(self):
        inputs = [("3", "2"), ("6", "1"), ("8", "5"), ("15", "4")]
        archive = Archive()
        def answer(pair):
            a, b = map(int, pair)
            return str(3*a - 2*b)
        model, rows, status = explore(archive.bank(), inputs, answer, additional=2)
        self.assertEqual(status, "proposed")
        self.assertEqual(model, ["number", "sum", [0, 3, -2, 0, 0, 0]])
        self.assertGreater(len(rows), 2)
        noisy = rows + [(("11", "2"), "999")]
        self.assertEqual(rank(noisy[::-1])[0], (len(rows), model))
        ticket, outputs = archive.begin("A", model, rows, [("7", "1"), ("1", "8")])
        self.assertEqual(outputs, ["19", "-13"])
        self.assertTrue(archive.settle(ticket, [True, True]))
        detached = json.loads(json.dumps(archive.bank()))
        cues = [(("5", "1"), "13"), (("7", "4"), "13")]
        self.assertEqual(infer(select(detached, cues), ("30", "5")), "80")
        self.assertIsNone(select(archive.bank(without=["A"]), cues))

    def test_budget_and_known_shortcut(self):
        pool = [("1", "2"), ("3", "5"), ("9", "2"), ("4", "1"), ("3", "4")]
        for policy, extra, count in (("first", 3, 2), ("fixed", 0, 2),
                                     ("active", 2, 4), ("random", 7, 5)):
            seen = []
            def missing(x):
                seen.append(x)
                return ""
            result, rows, status = explore(seed(), pool, missing, additional=extra,
                                           policy=policy, rng=random.Random(8))
            self.assertEqual((result, status), (None, "unexplained"))
            self.assertEqual([x for x, _ in rows], seen)
            self.assertEqual(len(set(seen)), count)
            self.assertEqual(len(seen), count)
        self.assertEqual(explore(seed(), pool, {pool[0]: "3", pool[1]: "8"}.__getitem__,
                                 additional=3), (None, [(pool[0], "3"), (pool[1], "8")], "known"))
        for bad in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                explore(seed(), pool, self.fail, additional=bad)

    def test_comparisons_and_active_disagreement(self):
        self.assertEqual(distinguish(seed()[:2], [("2", "2"), ("3", "2")], []), ("3", "2"))
        for op, tag, examples in (
            ("value", "number", [(("9", "12"), "12"), (("100", "3"), "100")]),
            ("length", "word", [(("apex", "z"), "apex"), (("p", "abc"), "abc")]),
            ("lexical", "word", [(("apex", "z"), "z"), (("p", "abc"), "p")]),
        ):
            branch = (2, [tag, op, 0])
            self.assertIn(branch, rank(examples))
            self.assertNotIn(branch, rank(examples, split=False))

    def test_input_and_weight_boundaries(self):
        self.assertEqual(infer(seed()[0], ("9"*12, "1")), "1000000000000")
        for pair in (("9"*13, "1"), ("", "b"), ("a", "1"), ("é", "a"), ("a"*101, "x")):
            with self.assertRaises(ValueError):
                infer(seed()[2] if pair[1].isalpha() else seed()[0], pair)
        for weight in (True, 1.0, 10**12+1):
            with self.assertRaises(ValueError):
                infer(["number", "sum", [0, weight, 0, 0, 0, 0]], ("1", "2"))


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.archive = Archive()
        self.model = ["number", "value", 0]
        self.rows = [(("5", "1"), "5"), (("4", "8"), "8")]
        self.tests = [("3", "11"), ("7", "4")]

    def offer(self):
        return self.archive.begin("A", self.model, self.rows, self.tests)

    def test_freeze_restart_and_replay(self):
        ticket, predictions = self.offer()
        with self.assertRaises(ValueError):
            self.offer()
        self.model[-1] = 1
        self.tests.reverse()
        predictions.clear()
        raw = self.archive.dump()
        restored = Archive.load(raw, checksum(raw))
        self.assertEqual(restored.bank(), seed())
        for token, bits in (("wrong", [True, True]), (ticket, [True]),
                            (ticket, [True, 1]), (ticket, [True, True, True])):
            with self.assertRaises(ValueError):
                restored.settle(token, bits)
            self.assertEqual(restored.dump(), raw)
        self.assertTrue(restored.settle(ticket, [True, True]))
        self.assertEqual(restored.bank(), seed() + [["number", "value", 0]])
        with self.assertRaises(ValueError):
            restored.settle(ticket, [True, True])

    def test_false_or_missing_feedback_cannot_learn(self):
        for bits in itertools.product((True, False, None), repeat=2):
            archive = Archive()
            ticket, _ = archive.begin("A", self.model, self.rows, self.tests)
            accepted = bits == (True, True)
            self.assertIs(archive.settle(ticket, list(bits)), accepted)
            raw = archive.dump()
            restored = Archive.load(raw, checksum(raw))
            self.assertEqual(restored.bank(), seed() + ([self.model] if accepted else []))
            self.assertEqual(restored.records[0]["feedback"], list(bits))

    def test_retry_cannot_use_previous_judgement(self):
        old, _ = self.offer()
        self.assertFalse(self.archive.settle(old, [None, True]))
        current, _ = self.offer()
        self.assertNotEqual(current, old)
        with self.assertRaises(ValueError):
            self.archive.settle(old, [True, True])
        self.assertTrue(self.archive.settle(current, [True, True]))
        with self.assertRaises(ValueError):
            self.offer()

    def test_only_requested_source_removed(self):
        self.archive.settle(self.offer()[0], [True, True])
        other = ["number", "value", 1]
        ticket, _ = self.archive.begin("B", other, [(("2", "5"), "2"), (("6", "4"), "4")],
                                       self.tests)
        self.archive.settle(ticket, [True, True])
        raw = self.archive.dump()
        restored = Archive.load(raw, checksum(raw))
        self.assertEqual(restored.bank(["A"]), seed()+[other])
        self.assertEqual(restored.bank(["B"]), seed()+[self.model])
        self.assertEqual(restored.bank(["A", "B"]), seed())
        restored.bank()[-1].clear()
        self.assertEqual(restored.dump(), raw)
        with self.assertRaises(ValueError):
            restored.bank(["missing"])

    def test_invalid_offers_leave_no_pending_state(self):
        for tests in (self.tests[:1], [self.rows[0][0], self.tests[1]],
                      [self.tests[0], list(self.tests[0])]):
            with self.subTest(tests=tests), self.assertRaises(ValueError):
                Archive().begin("A", self.model, self.rows, tests)
        with self.assertRaises(ValueError):
            self.archive.begin("A", self.model, self.rows[:1], self.tests)
        with self.assertRaises(ValueError):
            self.archive.begin("A", ["word", "splice", [["a", "drop_first", False]]],
                               [(("a", "b"), ""), (("c", "d"), "")],
                               [("cat", "dog"), ("red", "blue")])
        self.assertEqual(self.archive.dump(), Archive().dump())

    def test_reject_inconsistent_state_even_with_matching_checksum(self):
        ticket, _ = self.offer()
        for stage in ("pending", "records"):
            if stage == "records":
                self.archive.settle(ticket, [True, True])
            raw = self.archive.dump()
            with self.assertRaises(ValueError):
                Archive.load(raw+b" ", checksum(raw))
            mutations = [("predictions", ["11", "8"]), ("parent", "wrong"),
                         ("step", 8), ("tests", [["3", "11"]]*2)]
            if stage == "records":
                mutations.extend([("accepted", False), ("feedback", [True, None]),
                                  ("feedback", [True, 1])])
            for field, value in mutations:
                state = json.loads(raw)
                record = state[stage] if stage == "pending" else state[stage][0]
                record[field] = value
                if field == "tests":
                    record["predictions"] = ["11", "11"]
                bad = json.dumps(state, sort_keys=True, separators=(",", ":")).encode()
                with self.subTest(stage=stage, field=field), self.assertRaises(ValueError):
                    Archive.load(bad, checksum(bad))


if __name__ == "__main__":
    unittest.main()
