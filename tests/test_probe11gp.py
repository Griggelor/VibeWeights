"""GP controls at the request, event, restore and independent-worker boundaries."""
from dataclasses import replace
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import probe11gp as lab
from vibeweights.probe11gp import Move, Workshop
from vibeweights.specialists11gh import Expert, pin, wire


class ProbeTest(TestCase):
    def setUp(self):
        own = Expert.build('local', 'own', {'x': (0, 0), 'y': (4, 1)})
        self.state = Workshop.start('here', own, {'x': 0, 'y': 2}, (('other', 'x'), ('s', 'x')))
        self.check = Move('check', 'x', 's')
        self.take = Move('import', 'x', 's')
        self.raw = lab.gm.Head.build({'x': (-4, 3)}).pack()

    def test_choice_question_and_explicit_abstention(self):
        demand = {'x': 18, 'y': 12}
        self.assertEqual(self.state.choose(demand, 2), Move('check', 'x', 'other'))
        self.assertEqual(self.state.choose(demand, 1), Move('teach', 'x'))
        self.assertEqual(self.state.choose(dict.fromkeys(demand, 0), 2), Move('pass'))
        mature = replace(self.state, counts=(('x', 64), ('y', 64)), offers=())
        self.assertEqual(mature.choose(demand, 2), Move('pass'))
        pool = ((-1, 0), (1, -3), (2, 1))
        self.assertEqual(self.state.question(Move('teach', 'y'), pool), (1, -3))
        for bad in (True, 1.0, -1):
            with self.assertRaises(ValueError):
                self.state.choose({'x': bad, 'y': 1}, 2)

    def test_only_paid_relative_advantage_before_purchase(self):
        for gain in (0, -1):
            examined = lab.apply(self.state, self.check, gain, (1, 1))
            self.assertEqual(examined.head(), self.state.head())
            with self.assertRaises(ValueError):
                lab.apply(examined, self.take, self.raw)
        eligible = lab.apply(self.state, self.check, 1, (1, 1))
        self.assertEqual(eligible.choose({'x': 3, 'y': 1}, 1), self.take)
        other = lab.apply(eligible, Move('teach', 'y'), ((-1, 1), 1))
        self.assertEqual(other.checks, eligible.checks)
        changed = lab.apply(other, Move('teach', 'x'), ((-1, 1), 1))
        self.assertFalse(changed.checks)
        with self.assertRaises(ValueError):
            lab.apply(changed, self.take, self.raw)
        paid = lab.apply(eligible, self.take, self.raw)
        self.assertEqual(paid.costs, (1, 0, 1, 0))
        self.assertNotEqual(paid.head(), self.state.head())
        later = lab.apply(paid, Move('teach', 'x'), ((1, 1), 1))
        restored = Workshop.restore(later.pack(), pin(later.pack()))
        cut = restored.withdraw('s', 'x')
        self.assertEqual(cut.head(), lab.apply(self.state, Move('teach', 'x'), ((1, 1), 1)).head())
        self.assertEqual(cut.costs, (1, 1, 1, 0))
        with self.assertRaises(ValueError):
            lab.apply(cut, self.check, 1, (1, 1))

    def test_bound_input_recipient_revision_and_scope(self):
        original = self.state.approval(self.check, 1, (1, 1))
        for state, move, value, x in (
                (self.state, self.check, -1, (1, 1)),
                (self.state, self.check, 1, (-1, 1)),
                (self.state, Move('check', 'x', 'other'), 1, (1, 1)),
                (replace(self.state, owner='elsewhere'), self.check, 1, (1, 1)),
                (lab.apply(self.state, Move('pass'), None), self.check, 1, (1, 1))):
            with self.assertRaises(ValueError):
                state.observe(move, value, original, x)
        for gain in (True, -1.0, 2):
            with self.assertRaises(ValueError):
                lab.apply(self.state, self.check, gain, (1, 1))
        for rows in ({'y': (1, 1)}, {'x': (1,)}, {'x': (2, 1), 'y': (1, 1)}):
            with self.assertRaises(ValueError):
                lab.apply(replace(self.state, mode='gh'), self.take, lab.gm.Head.build(rows).pack())
        raw = json.loads(self.state.pack())
        raw[3][0][1] = False
        with self.assertRaises(ValueError):
            Workshop.restore(wire(raw), pin(wire(raw)))

    def test_four_real_branches_and_worker_types(self):
        rows = lab.run([22384])['rows']
        self.assertEqual([r[1] for r in rows], list(lab.WORLDS))
        self.assertEqual(len(set(tuple(r[8][:6]) for r in rows)), 1)
        for row in rows:
            self.assertEqual(len(bytes.fromhex(row[4][-1])), 10)
            self.assertEqual(len(row[8]), 2*len(lab.ARMS)+1)
        def changed(jobs):
            answers = [[] for _ in jobs]
            for i, (heads, tasks) in enumerate(jobs):
                answers[i] = [list(lab.gm.Head.restore(raw.encode(), expected).solve(tasks))
                              for raw, expected in heads]
            if answers[0]:
                answers[0][0][0] = bool(answers[0][0][0])
            return answers, pin(wire(answers))
        with patch.object(lab.lab, 'restart', changed), self.assertRaises(ArithmeticError):
            lab.run([22384])
