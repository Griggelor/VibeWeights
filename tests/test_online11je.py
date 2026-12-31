from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

from scripts import clock11je as timing
from scripts import online11je as lab
from vibeweights.effort11hy import Learner
from vibeweights.online11je import Online, ARMS
from vibeweights.source11is import Model, Receiver
from vibeweights.specialists11gh import pin, wire

ROOT = Path(__file__).resolve().parents[1]
FIRST = (((1, 1), 1),)
SOURCES = (('donor-a', (4, 1)), ('donor-b', (-4, -1)))
MODEL = Model((10_000_000,)+(0,)*15, (-1,)+(0,)*143)
BETA = (1,)*10


def actor(arm='gate_if'):
    return Online('unit', FIRST, SOURCES, MODEL, arm, BETA)


def reference(agent, arm, beta, model):
    e = agent.evidence()
    if arm == 'ix':
        return e.compile(model)
    if arm == 'fixed':
        return Receiver(e.word, e.initial, e.sources)._full
    if arm == 'gate_if':
        return e.bank(e.credits(model.gates))
    bank = Learner.from_paid(e.word, e.initial, tuple(row for _, row in e.sources), beta)
    for x, y in e.events:
        t = bank.issue(x)
        bank.finish(t, None if y is None else t.answer == int(y < 0))
    return bank.snapshot().bank


class Semantics(unittest.TestCase):
    def test_batch_rows_at_every_step(self):
        model = lab.previous.calibration()
        beta = lab.lab.old.ht.lab.coefficients()
        w = lab.lab.W[0]
        for seed in range(26584, 26592):
            own, sources, items, _, _ = lab.material(seed, w, 9 if seed%2 else 23, True)
            for arm in ARMS:
                a = Online(w, own, sources, model, arm, beta)
                tickets = {}
                for i, (x, _) in enumerate(items):
                    if i in (2, 6):
                        a.remove('a' if i == 2 else 'b')
                    expected = reference(a, arm, beta, model)
                    t, actual, _ = a.act(x)
                    self.assertEqual(actual, expected, (seed, arm, i))
                    self.assertEqual(t.choice.answer, int(sum(z*v for z, v in zip(x, expected)) < 0))
                    tickets[i] = t
                    if i and i % 4:
                        for k in (i, i-2):
                            if k in tickets:
                                item = tickets.pop(k)
                                y = items[k][1]
                                a.settle(item, None if y is None else item.choice.answer == y)
                for k, item in reversed(tickets.items()):
                    y = items[k][1]
                    a.settle(item, None if y is None else item.choice.answer == y)
                self.assertEqual(a.weights(), reference(a, arm, beta, model))

    def test_hole_is_not_in_the_reusable_prefix(self):
        for arm in ('if', 'gate_if'):
            a = actor(arm)
            t = a.issue((1, 0))
            a.settle(t, False)
            first, second = a.issue((2, 1)), a.issue((-1, 0))
            a.settle(second, True)
            late, _, work = a.act((0, -1))
            self.assertEqual((work.known, work.suffix, work.projected), (2, 1, 1))
            a.settle(first, None)
            a.settle(late, True)
            _, row, work = a.act((2, -1))
            self.assertEqual((work.visible, work.known, work.suffix, work.projected), (4, 3, 0, 2))
            self.assertEqual(row, reference(a, arm, BETA, MODEL))

    def test_changed_prior_invalidates_cache(self):
        model, beta = lab.previous.calibration(), lab.lab.old.ht.lab.coefficients()
        w = lab.lab.W[0]
        own, sources, data, _, _ = lab.material(26590, w, 9, True)
        a = Online(w, own, sources, model, 'gate_if', beta)
        reset = 0
        for x, y in data:
            t, row, work = a.act(x)
            self.assertEqual(row, reference(a, 'gate_if', beta, model))
            reset += work.reset
            a.settle(t, t.choice.answer == y)
        self.assertGreater(reset, 0)

    def test_early_accuracy_can_extend_beyond_hole(self):
        model, beta = lab.previous.calibration(), lab.lab.old.ht.lab.coefficients()
        w = lab.lab.W[0]
        own, sources, data, _, _ = lab.material(26586, w, 9, True)
        a = Online(w, own, sources, model, 'gate_if', beta)
        one = a.issue(data[0][0])
        for x, y in data[1:]:
            t, row, _ = a.act(x)
            self.assertEqual(row, reference(a, 'gate_if', beta, model))
            a.settle(t, t.choice.answer == y)
        a.settle(one, False)
        self.assertEqual(a.weights(), reference(a, 'gate_if', beta, model))

    def test_permutation_after_removal(self):
        for arm in ARMS:
            a = actor(arm)
            b = Online('unit', FIRST, SOURCES[::-1], MODEL, arm, BETA)
            for learner, order in ((a, range(3)), (b, reversed(range(3)))):
                tickets = [learner.issue(x) for x in ((1, 0), (0, 1), (2, -1))]
                learner.remove('donor-a')
                for i in order:
                    learner.settle(tickets[i], (False, None, True)[i])
                self.assertNotIn(b'donor-a', learner.pack())
                self.assertEqual(learner.weights(), reference(learner, arm, BETA, MODEL))
            self.assertEqual(a.weights(), b.weights())

    def test_modes_and_repeated_feature(self):
        for bad in (False, 'oracle', '', None):
            with self.assertRaises(ValueError):
                actor(bad)
        a = actor()
        t = a.issue((1, 0))
        original = a.pack()
        for x in ((1, 0), (1, 1), (False, 1), (0, 0), (1,), [1, 0]):
            with self.assertRaises(ValueError):
                a.act(x)
        with self.assertRaises(ValueError):
            a.remove('unknown')
        self.assertEqual(original, a.pack())
        a.settle(t, None)
        with self.assertRaises(ValueError):
            a.issue((1, 0))

    def test_invalid_receipts_do_not_mutate(self):
        a = actor()
        t = a.issue((1, 0))
        b = a.issue((0, 1))
        a.settle(b, None)
        a.remove('donor-a')
        original = a.pack()
        for bad in (replace(t, word='other'), replace(t, number=1), b,
                    actor().issue((1, 0)), replace(t, choice=b.choice),
                    replace(t, choice=replace(t.choice, answer=t.choice.answer ^ 1))):
            with self.assertRaises(ValueError):
                a.settle(bad, True)
        with self.assertRaises(ValueError):
            a.settle(t, 1)
        self.assertEqual(original, a.pack())
        a.settle(t, False)
        with self.assertRaises(ValueError):
            a.settle(t, True)

    def test_exactly_once(self):
        a = actor()
        ticket = a.issue((0, 1))

        def attempt(_):
            try:
                a.settle(ticket, True)
                return 1
            except ValueError:
                return 0

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt, range(32))), 1)
        self.assertEqual(len(a.evidence().events), 1)


class Restart(unittest.TestCase):
    def setUp(self):
        self.a = actor()
        self.pending = self.a.issue((1, 0))
        self.a.settle(self.a.issue((0, 1)), False)
        self.a.remove('donor-a')
        self.raw = self.a.pack()

    def test_reject_stale_and_noncanonical(self):
        self.a.settle(self.pending, False)
        with self.assertRaises(ValueError):
            Online.restore(self.raw, pin(self.a.pack()))
        for raw in (b'null', self.raw+b' ', b'[]', self.raw[:-1], self.raw.replace(b'gate_if', b'other')):
            with self.assertRaises(ValueError):
                Online.restore(raw, pin(raw))
        for index, value in ((0, None), (1, 'oracle'), (2, []), (3, 0), (4, [])):
            state = json.loads(self.raw)
            state[index] = value
            with self.assertRaises(ValueError):
                Online.restore(wire(state), pin(wire(state)))

    def test_reject_inner_corruption(self):
        for index, value in ((0, 'bad'), (1, [0, 0]), (2, True), (3, 'late')):
            state = json.loads(self.raw)
            state[4][-1][0][index] = value
            with self.assertRaises(ValueError):
                Online.restore(wire(state), pin(wire(state)))

    def test_clean_process_with_outstanding_receipt(self):
        code = """
import sys
sys.path.insert(0,sys.argv[1])
from vibeweights.online11je import Online
from vibeweights.specialists11gh import wire
actor = Online.restore(sys.stdin.buffer.read(), sys.argv[2])
actor.settle(actor.pending()[0], True)
sys.stdout.buffer.write(wire([actor.pack().decode(), actor.weights()]))
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', '-c', code,
                                 str(ROOT/'src'), pin(self.raw)], input=self.raw,
                                capture_output=True, timeout=30, check=True)
        self.a.settle(self.pending, True)
        self.assertEqual(result.stdout, wire([self.a.pack().decode(), self.a.weights()]))


class Simulation(unittest.TestCase):
    def test_independent_reconstruction_and_mutations(self):
        v = runpy.run_path(str(ROOT/'docs/evidence/pt11/judge11jc/verify_je.py'))
        for seed, cell in ((26590, lab.CELLS[0]), (26591, lab.CELLS[-1])):
            expected = v['trial'](seed, cell, v['calibration'](), {})
            actual = lab.trial(seed, cell, lab.previous.calibration(), lab.lab.old.ht.lab.coefficients())
            v['check'](actual, expected)
            for path in ((0, 1, 0, 1), (0, 1, 0, 3, 2), (0, 1, 1, 4, 1),
                         (0, 2, 5), (0, 3), (0, 4), (0, 5), (1,)):
                forged = cursor = json.loads(wire(actual))
                for i in path[:-1]:
                    cursor = cursor[i]
                cursor[path[-1]] = None
                with self.assertRaises(ValueError):
                    v['check'](forged, expected)

    def test_factors_and_time_controls(self):
        self.assertEqual(len(set(lab.CELLS)), 32)
        self.assertEqual([*lab.PANELS[0], *lab.PANELS[1]], list(range(26712, 26776)))
        model, beta = lab.previous.calibration(), lab.lab.old.ht.lab.coefficients()
        for case in timing.CASES:
            args = timing.course(26584), case, model, beta
            fast, first = timing.exercise(*args, True, (16, 48))
            slow, second = timing.exercise(*args, False, (16, 48))
            self.assertEqual(first, second)
            self.assertEqual([r['trace'] for r in fast], [r['trace'] for r in slow])
            a, b = fast[-1]['cost'], slow[-1]['cost']
            self.assertEqual(b[1], b[3])
            if case[1] == 'hole':
                self.assertEqual(a[1], a[3])
            elif case[0] == 'if':
                self.assertLess(a[3], b[3])


if __name__ == '__main__':
    unittest.main()
