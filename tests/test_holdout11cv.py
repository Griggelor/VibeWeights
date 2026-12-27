"""Independent controls for the CV word and cross-topic exam."""
from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import holdout11cv as cv
import meaning11cs as cs
from vibeweights.implication11ch import Head


HIGH = set(('searing scalding blistering sizzling breakneck hurried racing supersonic '
            'gigantic colossal vast gargantuan roaring clamorous resounding earsplitting').split())
LOW = set(('frosty arctic glacial subzero dawdling creeping languid lumbering '
           'microscopic diminutive puny undersized noiseless inaudible soundless whispering').split())


def ideal(topic, word):
    if word in HIGH:
        return 1
    if word in LOW:
        return -1
    raise AssertionError('unexpected word')


class Fresh(unittest.TestCase):
    def test_inventory_and_plan(self):
        plan = (ROOT / 'docs/PT11CV_PLAN.md').read_text(encoding='utf-8')
        seen = {word.casefold() for groups in cs.WORDS.values()
                for words in groups for word in words.split()}
        self.assertEqual(set(cv.FRESH), set(cs.WORDS))
        for topic, (low, high) in cv.FRESH.items():
            self.assertIn(f"| {topic} | {' '.join(low)} | {' '.join(high)} |", plan)
            for group, allowed in ((low, LOW), (high, HIGH)):
                self.assertEqual(len(group), 4)
                for w in group:
                    self.assertRegex(w, '^[a-z]+$')
                    self.assertIn(w, allowed)
                    self.assertNotIn(w.casefold(), seen)
                    seen.add(w.casefold())
        self.assertEqual(len(seen), 88)

    def test_balanced_logic_and_negation(self):
        labels = {t: {w: ideal(t, w) for group in groups for w in group}
                  for t, groups in cv.FRESH.items()}
        cases = tuple(cv._exam(labels))
        self.assertEqual(len(cases), 6144)
        counts = Counter()
        for (t, a), (u, b), z, reverse, sign, gold in cases:
            self.assertNotEqual(t, u)
            # Derive the condition directly instead of enumerating worlds again.
            trigger = (-1 if reverse else 1)
            forced = (ideal(t, a)*sign == trigger and b in HIGH)
            self.assertEqual(gold, trigger*z if forced else 0)
            counts[reverse, sign, gold] += 1
        for reverse in (False, True):
            for sign in (-1, 1):
                self.assertEqual([counts[reverse, sign, v] for v in (-1, 0, 1)], [192, 1152, 192])

    def test_ideal_real_ch_against_direct_and_ablations(self):
        calls = []

        def observe(topic, word):
            calls.append((topic, word))
            return np.int64(ideal(topic, word))

        report = cv.run(observe)
        self.assertEqual(len(calls), 32)
        self.assertEqual({w for t, w in calls}, HIGH | LOW)
        self.assertEqual(calls, sorted(calls))
        self.assertEqual(report['words']['hits'], 32)
        self.assertEqual(report['words']['ties'], 0)
        self.assertEqual((report['cases'], report['forced'], report['conflicts_blocked']),
                         (6144, 1536, 16))
        self.assertLess(len(json.dumps(report, allow_nan=False)), 2500)
        p = report['paths']
        self.assertEqual(p['model'], p['ideal'])
        solved = dict(hits=768, missed=0, wrong=0, withheld=2304, unsupported=0)
        silent = dict(hits=0, missed=768, wrong=0, withheld=2304, unsupported=0)
        self.assertEqual(p['ideal']['ch'], dict(forward=silent, reverse=solved))
        self.assertEqual(p['ideal']['direct'], dict(forward=solved, reverse=solved))
        self.assertEqual(p['off']['missing_signal'], 6144)
        for key in ('ch', 'direct'):
            self.assertEqual(p['off'][key], dict(forward=silent, reverse=silent))

    def test_single_flip_distinguishes_false_claims_from_missed_answers(self):
        # As a start word, one reversal loses 24 conclusions and adds 24
        # unsupported ones per role. As a middle word it gates 48 more.
        for changed, lost, extra in [('searing', 72, 24), ('frosty', 24, 72)]:
            report = cv.run(lambda t, w: (-1 if w == changed else 1) * ideal(t, w))
            self.assertEqual(report['words']['hits'], 31)
            self.assertEqual(report['words']['topic_hits']['temperature'], 7)
            expected = dict(hits=768-lost, missed=lost, wrong=0,
                            withheld=2304-extra, unsupported=extra)
            row = report['paths']['model']
            self.assertEqual(row['ch']['reverse'], expected)
            self.assertEqual(row['direct'], dict(forward=expected, reverse=expected))
            self.assertEqual(row['ch']['forward']['unsupported'], 0)

    def test_unknown_either_position_and_bad_votes(self):
        p = cv.run(lambda t, w: 0 if w == 'searing' else ideal(t, w))
        self.assertEqual(p['words']['ties'], 1)
        row = p['paths']['model']
        self.assertEqual(row['missing_signal'], 384)
        self.assertEqual(row['ch']['reverse'], dict(hits=696, missed=72, wrong=0,
                                                   withheld=2304, unsupported=0))
        q = cv.run(lambda t, w: 0)['paths']
        self.assertEqual(q['model'], q['off'])
        for bad in (None, True, False, np.bool_(True), 2, -2, 1.0, '0', np.nan):
            with self.subTest(vote=bad), self.assertRaises(ValueError):
                cv.run(lambda t, w: bad)

    def test_absent_head_never_replaced_by_oracle(self):
        with patch.object(cv, 'archive', return_value=Head.from_votes([None]*4)):
            p = cv.run(ideal)['paths']
        self.assertEqual(p['model']['ch'], p['off']['ch'])
        self.assertEqual(p['model']['direct']['reverse']['hits'], 768)

    def test_conflict_guard_rejects_broken_head_result(self):
        original = cv.infer

        def bad(head, edges, facts, query):
            # Lose a premise only in conflict cases.
            return original(head, edges, facts[:1], query)

        with patch.object(cv, 'infer', bad), self.assertRaises(ArithmeticError):
            cv.run(ideal)
