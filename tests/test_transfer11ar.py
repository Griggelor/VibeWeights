import copy
from pathlib import Path
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from exam11ar import answer
from transfer11ar import (CASES, TABLE, CORRECTED, lesson, mark, questions, evaluate,
                          revise, Learner, prompt, worker)


class TransferTest(unittest.TestCase):
    def setUp(self):
        self.state, self.log = lesson(TABLE.__getitem__)

    def test_entropy_and_disagreement(self):
        self.assertEqual(len({(tuple(r['ops']), r['x']) for r in self.log}), 12)
        self.assertEqual(self.state['direction'], [3, 0])
        self.assertEqual(self.log[-1]['hypothesis'], [0, 0])
        for r in self.log[8:11]:
            self.assertNotEqual(*r['hypothesis'])
        self.assertRaises(ValueError, Learner().ask, [(a, x) for a in range(2) for x in range(4)])

    def test_rejected_feedback_never_leaks(self):
        empty, rows = lesson(lambda t: (TABLE[t]+1) % 4)
        self.assertFalse(any(r['confirmed'] for r in rows))
        self.assertEqual(empty, dict(Learner(11).save(), direction=[0, 0]))
        self.assertEqual(mark(answer(empty, questions()))['abstained'], 480)

    def test_worker_on_unseen_items(self):
        self.assertTrue(all(len(ops) >= 3 for ops, _ in CASES))
        outputs = worker(dict(first=self.state, neutral=dict(self.state, direction=[0, 0])))
        self.assertEqual(mark(outputs['first'])['correct'], 480)
        self.assertGreater(mark(outputs['neutral'])['abstained'], 0)
        self.assertRaises(ValueError, answer, dict(self.state, history=self.log), [])

    def test_change_revoke_rollback(self):
        old = copy.deepcopy(self.state)
        change, remove = revise(self.state)
        change['direction'] = [1, 0]
        remove['direction'] = [1, 0]
        outputs = worker(dict(a=change, b=remove, c=self.state))
        self.assertEqual(mark(outputs['a'], CORRECTED)['correct'], 480)
        revoked = mark(outputs['b'], revoked=True)
        self.assertEqual(revoked['unsafe'], 0)
        self.assertEqual(revoked['correct']+revoked['unknown'], 480)
        self.assertEqual(old, self.state)
        self.assertEqual(mark(outputs['c'])['correct'], 480)

    def test_transcript_reordering_and_dropout(self):
        rows = [dict(depth=k, prompt=prompt(r['ops'], r['x']), ids=[1, 2, 3, 4], top=1,
                     logits=np.eye(4)[r['answer']].tolist(), tokens=30, seconds=1, layers=8+24*k)
                for k in (1, 2, 4) for r in self.log]
        rows[1], rows[0] = rows[0], rows[1]
        with self.assertRaises((AssertionError, ValueError, RuntimeError)):
            evaluate(rows)
        with self.assertRaises((AssertionError, ValueError, RuntimeError)):
            evaluate(rows[:-1])

    def test_isolated_direction_and_fact(self):
        from transfer11ar import diagnose
        incomplete, logs = lesson(lambda t: TABLE[t] if t != prompt([0], 3)
                                  and 'then' not in t else (TABLE[t]+1) % 4)
        frozen = copy.deepcopy(incomplete)
        result = diagnose({'states': {'4': incomplete}, 'lessons': {'4': logs}})
        scores = result['scores']
        self.assertEqual(incomplete, frozen)
        self.assertEqual(result['primitive'], [0, 3])
        self.assertEqual(scores['both']['correct'], 480)
        self.assertEqual(len(result['pairs']), 10)
        self.assertLess(result['mean_random'], scores['both']['correct'])
        for group in ('direction', 'primitive'):
            self.assertLess(scores['neither']['correct'], scores[group]['correct'])
            self.assertLess(scores[group]['correct'], 480)
