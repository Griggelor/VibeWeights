"""Early role decisions, false confidence, cost accounting and retraction."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from vibeweights.role11e import CODES, HEADS, ROUTES, Record, infer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import roles11f as lab
finally:
    sys.path.pop(0)


def signal(i):
    return (i/20., 0., 0., 1.)


def records(n, p=.95):
    return [Record(c, signal(i), (p, 0.), c == CODES[0])
            for i, c in enumerate(CODES*n)]


class EarlyRoles(unittest.TestCase):
    def test_require_complete_pairs_and_strict_mean_margin(self):
        self.assertEqual(lab.assignment(records(1)), ROUTES)
        for n in range(2, 9):
            with self.subTest(pairs=n):
                rows = records(n)
                self.assertEqual(lab.assignment(rows), (HEADS,))
                self.assertEqual(lab.assignment(rows[:-1]), ROUTES)
                self.assertEqual(lab.assignment(records(n, .1)), ROUTES)
                self.assertEqual(lab.assignment(records(n, .1001)), (HEADS,))
                self.assertEqual(lab.assignment([replace(r,confirmed=True) for r in rows]), ROUTES)
                lab.check_retraction(rows)
        self.assertEqual(lab.assignment(records(8)), infer(records(8)))
        self.assertEqual(lab.assignment(records(9)), ROUTES)

    def test_duplicate_conflict_and_invalid_evidence(self):
        rows = records(3)
        repeated = [rows[0], rows[1], *rows]
        self.assertEqual(lab.assignment(repeated), ROUTES)
        repeated[0] = replace(rows[0], confirmed=False)
        self.assertEqual(lab.assignment(repeated), ROUTES)
        for fields in (dict(confirmed=1), dict(scores=(.3, float("nan"))),
                       dict(x=(0., 0., 0., 0.)), dict(code="a")):
            with self.assertRaises(ValueError):
                lab.assignment([replace(rows[0], **fields), *rows[1:]])

    def test_early_answer_can_be_wrong_and_future_labels_are_hidden(self):
        picks = [[(signal(2*i+j), (1., 0.)) for i in range(8)] for j in range(2)]
        calls = []
        def ask(code, x):
            calls.append((code,x))
            return int((code == CODES[0]) != (x[0] < .2))

        early, rows = lab.interview(picks, ask, False)
        self.assertEqual(early, (HEADS[::-1],))
        self.assertEqual(len(rows), len(calls))
        self.assertEqual([code for code,_ in calls], list(CODES)*2)
        calls.clear()
        fixed, all_rows = lab.interview(picks, ask, True)
        self.assertEqual(len(calls), 16)
        self.assertEqual(fixed, (HEADS,))
        self.assertEqual(rows, all_rows[:4])

    def test_open_when_heads_agree_and_no_signal_reuse(self):
        blocked, calls = set(), []
        def same(o,x):
            calls.append((o,x))
            return .5
        result = lab.exam(1582, "near", same, blocked)
        self.assertEqual(result["forwards"], 128)
        self.assertEqual(len(calls), 4*128)
        self.assertEqual(len(blocked), 64)
        self.assertEqual({x for _,x in calls}, blocked)
        self.assertEqual(set(result["routing"]), set(lab.ARMS))
        for counts in result["routing"].values():
            self.assertEqual(counts, dict(open=2, correct=0, wrong=0, labels=32))
        with self.assertRaises(ValueError):
            lab.exam(1582, "near", same, blocked)
        self.assertEqual(len(calls), 4*128)

    def test_active_disagreements_and_actual_query_counts(self):
        for world in ("near", "far", "unrelated"):
            with self.subTest(world=world):
                truth = lab.teacher(1583, world)
                predict = lambda o,x: float(truth(o,x))
                calls = []
                def log(o,x):
                    calls.append((o,x))
                    return truth(o,x)
                with patch.object(lab, "teacher", return_value=log):
                    rows = lab.exam(1583, world, predict, set())["routing"]
                self.assertEqual(rows["active"], dict(correct=2, open=0, wrong=0, labels=8))
                self.assertEqual(sum(r["labels"] for r in rows.values()), len(calls))
                self.assertTrue(all(truth("a",x)!=truth("b",x) for _,x in calls[:8]))
                for mode, counts in rows.items():
                    self.assertEqual(counts["correct"] + counts["open"], 2)
                    if mode.endswith("8"):
                        self.assertEqual(counts["labels"], 32)

    def test_invalid_predictions_and_context_do_not_reserve_exam(self):
        blocked = set()
        for world, val in (("bad",.5), ("far",False), ("near",1.01)):
            with self.assertRaises(ValueError):
                lab.exam(1584, world, lambda o,x: val, blocked)
        self.assertFalse(blocked)
