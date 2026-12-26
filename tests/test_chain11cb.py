from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import chain11cb as lab
from vibeweights.chain11cb import Table, apply, encode, packet, run


class Chains(unittest.TestCase):
    def test_feedback_is_prediction_and_never_uses_answers(self):
        observations = []

        class Spy:
            def step(self, ids, given, op):
                observations.append((ids.tolist(), given.tolist(), op.tolist()))
                return (given+2) % 4  # deliberately wrong and independent of both commands

        first, end = run(Spy(), np.array([4, 8]), np.array([-1, 0]), np.array([[0, 1], [1, 0]]))
        self.assertEqual(observations, [([4, 8], [-1, 0], [0, 1]), ([-1, -1], [1, 2], [1, 0])])
        self.assertEqual(first.tolist(), [1, 2])
        self.assertEqual(end.tolist(), [3, 0])

    def test_known_paths_noncommutation_and_priority(self):
        groups, old, target = lab.world(32800)
        p, a, b = [groups[s] for s in 'PAB']
        blocks = (lab.lessons(np.r_[p, a], old, generic=True), lab.lessons(a, target),
                  lab.lessons(b, target))
        self.assertEqual([len(x[0]) for x in blocks], [352, 160, 160])
        self.assertTrue(all(x[2].ndim == 1 for x in blocks))
        self.assertTrue((old[a] != target[a]).all())
        self.assertFalse(set(b).intersection(blocks[0][0]))
        table = Table.from_lessons(*blocks)
        obj = int(np.flatnonzero(target == 2)[0])
        cmds = np.array([[0, 1], [1, 0], [0, 1]])
        first, end = run(table, np.full(3, obj), np.array([0, 0, -1]), cmds)
        self.assertEqual(first.tolist(), [1, 1, 3])
        self.assertEqual(end.tolist(), [0, 2, 3])
        self.assertEqual(lab.answer(np.array([0, 0, 2]), cmds).tolist(), [0, 2, 3])
        with self.assertRaises(ValueError):
            Table.from_lessons(blocks[0], blocks[1])
        corrupted = tuple(x.copy() for x in blocks[2])
        corrupted[-1][-1] = (corrupted[-1][-1]+1) % 4
        with self.assertRaises(ValueError):
            Table.from_lessons(*blocks, corrupted)

    def test_unseen_mixed_commands_and_counterfactuals(self):
        _, _, facts = lab.world(82802)
        sizes = []
        for commands in lab.chains(82802):
            self.assertTrue((commands.min(1) != commands.max(1)).all())
            self.assertGreater(commands.shape[1], 1)
            self.assertEqual(len(np.unique(commands, axis=0)), len(commands))
            sizes.append(len(commands))
            ids, given, ops, _, y, _ = lab.exam(facts, commands)
            self.assertTrue((given != facts[ids]).all())
            for i in range(0, len(y), 37):
                s = int(given[i] if given[i] >= 0 else facts[ids[i]])
                for op in ops[i]:
                    if not op:
                        s = (s + 1) % 4
                    elif s < 2:
                        s = 1 - s
                self.assertEqual(s, y[i])
        self.assertEqual(sizes, [2, 6, 20, 20, 20, 20])

    def test_exact_row_transfer_and_rejection(self):
        base = tuple(np.zeros(s) for s in [(54, 64), 64, (64, 4), 4])
        branch = tuple(x.copy() for x in base)
        branch[0][22, 8] = 4
        delta = packet(base, branch, [22])
        result = apply(base, delta)
        self.assertEqual(result[0][22, 8], 4)
        self.assertEqual(base[0][22, 8], 0)
        with self.assertRaises(ValueError):
            apply(base, delta, delta)
        for indices in ([22, 22], [-1], [48], [21]):
            with self.assertRaises(ValueError):
                packet(base, branch, indices)
        branch[2][1, 2] = .25
        with self.assertRaises(ValueError):
            packet(base, branch, [22])
        with self.assertRaises(ValueError):
            encode(np.array([-1]), np.array([-1]), np.array([0]))

    def test_factual_update_changes_only_published_rows(self):
        groups, old, target = lab.world(32802)
        p, a, b = [groups[s] for s in 'PAB']
        base = lab.train(lab.lessons(np.r_[p, a], old, generic=True), 32802)
        left = lab.train(lab.lessons(a, target), 32803, start=base, subset=a)
        right = lab.train(lab.lessons(b, target), 32804, start=base, subset=b)
        changed = np.flatnonzero((left[0] != base[0]).any(1))
        np.testing.assert_array_equal(changed, np.sort(a))
        for u, v in zip(left[1:], base[1:], strict=True):
            np.testing.assert_array_equal(u, v)
        merged = apply(base, packet(base, left, a), packet(base, right, b))
        restored = apply(merged, (a, base[0][a]))
        for u, v in zip(restored, right, strict=True):
            self.assertEqual(u.tobytes(), v.tobytes())
        commands = np.tile([0, 1], (len(a), 1))
        first, _ = run(lab.Network(merged), a, np.full(len(a), -1), commands)
        np.testing.assert_array_equal(first, (target[a]+1) % 4)

    def test_incomplete_measurement_cannot_pass(self):
        with self.assertRaises(ValueError):
            lab.summary([], 32800)
