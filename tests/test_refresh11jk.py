from dataclasses import replace
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest

from scripts import clock11jk as clock
from scripts import refresh11jk as lab
from vibeweights.online11je import Online
from vibeweights.refresh11jk import ARMS, Refresh, learn
from vibeweights.specialists11gh import pin, wire

ROOT = Path(__file__).resolve().parents[1]
POLICY = (1, 0, 1, 1, 1, 0)


class Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = lab.settings()
        cls.word = lab.je.lab.W[0]
        cls.data = lab.je.material(26590, cls.word, 9, True)

    def actor(self, arm='learned', policy=POLICY, reuse=True):
        return Refresh(self.word, *self.data[:2], self.params[0], arm, self.params[1], policy, reuse=reuse)

    def test_policy_requires_strict_gain(self):
        self.assertEqual(learn(((0, 0, 4), (0, 1, 1), (2, 1, 4))*2), (0, 0, 1)*2)
        for t in ((), ((-1, 0, 1),)*6, ((True, 1, 0),)*6, ((1, 0),)*6):
            with self.assertRaises(ValueError):
                learn(t)
        for bad in ((0,)*5, (2,)*6, (False,)*6, [0]*6):
            with self.assertRaises(ValueError):
                self.actor(policy=bad)
        with self.assertRaises(ValueError):
            self.actor('oracle')

    def test_original_je_with_delays_removals_and_noise(self):
        for arm in ('if', 'gate_if'):
            for seed in (26590, 26591):
                data = lab.je.material(seed, self.word, 23, True)
                n = len(data[2])-4
                a = Refresh(self.word, *data[:2], self.params[0], arm, self.params[1], POLICY)
                b = Online(self.word, *data[:2], self.params[0], arm, self.params[1])
                schedules = ({}, {})
                for i, (x, y) in enumerate(data[2]):
                    if i in (n//2, n+1):
                        for actor in (a, b):
                            actor.remove('a' if i < n else 'b')
                    self.assertEqual(a.weights(), b.weights())
                    for actor, tickets in zip((a, b), schedules, strict=True):
                        tickets[i] = actor.issue(x)
                        for j in (i, i-2) if i % 3 else ():
                            if j in tickets:
                                t = tickets.pop(j)
                                label = data[2][j][1]
                                actor.settle(t, None if label is None else label == t.choice.answer)
                self.assertEqual(a.weights(), b.weights())

    def test_all_arms_against_replay_and_each_restart(self):
        for arm in ARMS:
            for mode in (lab.CELLS[0], lab.CELLS[-1]):
                args = self.word, self.data, mode, self.params, arm, POLICY
                base = lab.play(*args)
                for other in (lab.play(*args, reuse=False), lab.play(*args, restart=True)):
                    self.assertEqual((base[:2], base[4]), (other[:2], other[4]))
                    self.assertEqual(other[2][0], other[2][1])
                    self.assertLessEqual(base[2][1], other[2][1])

    def test_full_weights_and_preview(self):
        for arm in ARMS:
            a = self.actor(arm)
            b = self.actor(arm, reuse=False)
            for x, y in self.data[2]:
                raw = a.pack()
                before = a.weights()
                self.assertEqual(raw, a.pack())
                self.assertEqual(before, b.weights())
                c = Refresh.restore(raw, pin(raw))
                for actor in (a, b, c):
                    t, row, _ = actor.act(x)
                    self.assertEqual(row, before)
                    actor.settle(t, t.choice.answer == y)
                self.assertEqual(c.weights(), a.weights())

    def test_gap_closing_invalidates_only_if_inserted(self):
        for status in (True, False, None):
            a = self.actor('if')
            b = self.actor('if', reuse=False)
            steps = self.data[2]
            early = [actor.issue(steps[0][0]) for actor in (a, b)]
            for x, y in steps[1:5]:
                t, row, work = a.act(x)
                s, full, _ = b.act(x)
                self.assertEqual(row, full)
                self.assertLessEqual(work.projected, 1)
                a.settle(t, y == t.choice.answer)
                b.settle(s, y == s.choice.answer)
            for actor, first in zip((a, b), early, strict=True):
                actor.settle(first, status)
            _, row, work = a.act(steps[5][0])
            self.assertEqual(row, b.weights())
            self.assertEqual(work.projected, 1 if status is None else 5)

    def test_schedule_and_prevent_leakage(self):
        for arm, expected in (('frozen', [0]), ('double', [0, 1, 2, 4, 8]),
                              ('four', [0, 4, 8, 12]), ('learned', [0, 1, 2, 4, 8])):
            a = self.actor(arm, (1,)*6)
            positions = []
            for i, (x, y) in enumerate(self.data[2]):
                t, _, cost = a.act(x)
                self.assertEqual(cost.known, i)
                if cost.ratings:
                    positions.append(i)
                a.settle(t, y == t.choice.answer)
            self.assertEqual(positions, [i for i in expected if i < len(self.data[2])])

    def test_invalid_messages_and_actions_leave_state_intact(self):
        a = self.actor()
        x, y = self.data[2][:2]
        t = a.issue(x[0])
        u = a.issue(y[0])
        a.settle(u, None)
        a.remove('a')
        original = a.pack()
        for bad in (u, replace(t, number=1), self.actor().issue(x[0])):
            with self.assertRaises(ValueError):
                a.settle(bad, True)
        with self.assertRaises(ValueError):
            a.settle(t, 1)
        with self.assertRaises(ValueError):
            a.remove('a')
        with self.assertRaises(ValueError):
            a.issue(x[0])
        self.assertEqual(a.pack(), original)
        self.assertEqual(json.loads(original)[-1][3][0][0], 'b')

    def test_checkpoint_boundary(self):
        a = self.actor('double')
        steps = self.data[2]
        a.settle(a.issue(steps[0][0]), True)
        a.issue(steps[1][0])
        a.issue(steps[2][0])
        raw = a.pack()
        with self.assertRaises(ValueError):
            Refresh.restore(raw, pin(raw+b' '))
        for idx, value in ((0, 'old'), (1, 'oracle'), (2, []), (3, [0]*5), (4, 1),
                           (5, [0, 0]), (5, [True]), (5, [1]), (5, [-1]), (5, [3]), (6, [])):
            data = json.loads(raw)
            data[idx] = value
            invalid = wire(data)
            with self.assertRaises(ValueError):
                Refresh.restore(invalid, pin(invalid))

    def test_clean_process_with_stale_prior_and_outstanding_feedback(self):
        a = self.actor('four')
        for i, (x, y) in enumerate(self.data[2][:7]):
            t = a.issue(x)
            if i:
                a.settle(t, y == t.choice.answer)
        raw = a.pack()
        code = """
import sys
sys.path.insert(0,sys.argv[1])
from vibeweights.refresh11jk import Refresh
from vibeweights.specialists11gh import wire
actor = Refresh.restore(sys.stdin.buffer.read(), sys.argv[2])
actor.settle(actor.pending()[0], True)
sys.stdout.buffer.write(wire([actor.pack().decode(), actor.weights()]))
"""
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', '-c', code,
                                 str(ROOT/'src'), pin(raw)], input=raw,
                                capture_output=True, timeout=30, check=True)
        a.settle(a.pending()[0], True)
        self.assertEqual(result.stdout, wire([a.pack().decode(), a.weights()]))

    def test_reference_mutations(self):
        r = runpy.run_path(str(ROOT/'docs/evidence/pt11/transfer11ji/verify_jk.py'))
        gates = r['je']['calibration']()[0]
        seeds = range(26590, 26592)
        fit = lab.fit(self.params, seeds)
        expected = r['training'](gates, seeds)
        r['check'](fit, expected)
        for field in fit:
            with self.assertRaises(ValueError):
                r['check']({**fit, field: None}, expected)
        for seed, cell in zip(seeds, (lab.CELLS[0], lab.CELLS[-1]), strict=True):
            actual = lab.trial(seed, cell, True, self.params, POLICY)
            expected = r['trial'](seed, cell, True, gates, POLICY)
            r['check'](actual, expected)
            for path in ((0,), (1, 0, 1), (1, 1, 2), (1, 2, 3, 5), (1, 3, 4, 6),
                         (2, 0, 0), (2, 2, 1), (2, 6, 2), (2, 6, 3), (3,)):
                altered = cursor = json.loads(wire(actual))
                for key in path[:-1]:
                    cursor = cursor[key]
                cursor[path[-1]] = None
                with self.assertRaises(ValueError):
                    r['check'](altered, expected)

    def test_long_gap_and_full_replay(self):
        for gap in (False, True):
            args = clock.je.course(26584), gap, self.params, POLICY
            for method, control in (('if', 'je_if'), ('learned', 'full')):
                a, b = [clock.exercise(*args, k, (16, 40)) for k in (method, control)]
                self.assertEqual(a[1], b[1])
                self.assertEqual([x['trace'] for x in a[0]], [x['trace'] for x in b[0]])
                if gap:
                    self.assertLess(a[0][-1]['projected'], b[0][-1]['projected'])


if __name__ == '__main__':
    unittest.main()
