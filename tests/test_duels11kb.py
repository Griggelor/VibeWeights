"""KB control paths, cost equality, withdrawal and adversarial evidence checks."""
import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

import numpy as np

import duels11kb as runner
from vibeweights import compact11jn as compact, duels11kb as kb, portable11jg as wire
from vibeweights import experts11jg as jg

HERE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/utility11jy'
REF = runpy.run_path(str(HERE/'verify_kb.py'))


def packet(pairs, values):
    bank = np.zeros((10+len(pairs), 2), dtype=int)
    bank[10:, 1] = values
    return wire.encode(b'JG1D', 1, tuple((a, 2**b) for a, b in pairs), bank)


class Duels(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[0]], int)

    def test_incumbent_changes_twice_and_an_unpaid_pair_cannot_switch(self):
        head = packet([(0, 1), (0, 2), (1, 2), (1, 3)], [-1, 10, -1, -3])
        self.assertEqual(kb.duel(head, self.x).tolist(), [[0, 1, 2, 3, 1, 1, 2, 2, 2, 2]])
        self.assertEqual(wire.apply(head, self.x)[0, 4], 1)

    def test_missing_first_duel_does_not_veto_third_place(self):
        head = packet([(0, 2)], [-1])
        self.assertEqual(kb.duel(head, self.x)[0, 4:].tolist(), [0, 0, 2, 1, 2, 1])

    def test_zero_prefers_smaller_class_even_when_it_challenges(self):
        bank = np.zeros((11, 2), int)
        bank[3, 1] = 1
        head = wire.encode(b'JG1D', 1, ((0, 8),), bank)
        self.assertEqual(kb.duel(head, self.x)[0, :6].tolist(), [3, 0, 1, 2, 0, 1])

    def test_packet_permutation_preserves_canonical_signs_and_winners(self):
        values = [1 if i%2 else -1 for i in range(45)]
        a = packet(kb.PAIRS, values)
        b = packet(kb.PAIRS[::-1], values[::-1])
        np.testing.assert_array_equal(kb.duel(a, self.x), kb.duel(b, self.x))
        np.testing.assert_array_equal(kb.all_pairs(a), kb.all_pairs(b))
        voted = kb.ballot(compact.pack(kb.all_pairs(b)), self.x)
        self.assertEqual(voted[0, 1:].tolist(), [int(v < 0) for v in values])

    def test_pair_only_boundary_and_jn_size(self):
        for duties in [((1, 1),), ((0, 6),)]:
            head = wire.encode(b'JG1D', 1, duties, np.zeros((11, 2), int))
            with self.assertRaises(ValueError):
                kb.duel(head, self.x)
        with self.assertRaises(ValueError):
            kb.all_pairs(packet([(0, 1)], [1]))
        with self.assertRaises(ValueError):
            kb.ballot(compact.pack(np.zeros((10, 2), int)), self.x)
        with self.assertRaises(ValueError):
            kb.duel(packet([], [])[:-1], self.x)

    def test_tied_all_pairs_ballot_uses_lowest_class(self):
        # Classes 0,1,2 form a cycle and all beat all remaining classes.
        head = packet(kb.PAIRS, [-1 if p == (0, 2) else 0 for p in kb.PAIRS])
        self.assertEqual(kb.ballot(compact.pack(kb.all_pairs(head)), self.x)[0, 0], 0)

    def test_jn_signs_with_negative_bias_and_nontrivial_divisor(self):
        bank = np.tile([6, -7], (45, 1))
        reduced = compact.reduce_votes(bank)
        inputs = np.array([[0], [1], [2]])
        self.assertEqual(kb.ballot(compact.pack(reduced), inputs)[:, 0].tolist(), [9, 9, 0])
        self.assertEqual(compact.pack(reduced), REF['binary'](reduced))
        self.assertLess(len(compact.pack(np.tile(reduced, (1, 9)))),
                        len(compact.pack(np.tile(bank, (1, 9)))))


class Boundaries(unittest.TestCase):
    def test_panel_is_exclusive_before_nine_hundred(self):
        y = np.tile(np.arange(10), 902)
        x = np.arange(len(y))[:, None]
        _, _, _, images, _ = runner.panel(('test', x, y, x, y))
        self.assertEqual(images[:, 0].tolist(), list(range(8000, 9000)))
        with self.assertRaises(ValueError):
            runner.panel(('test', x, y, x[:8999], y[:8999]))

    def test_unbalanced_or_wrongly_priced_purchase_fails(self):
        own = np.zeros((10, 2), int)
        group = np.arange(240).reshape(10, 24, 1)
        later = np.array([[1], [3]]), np.array([4, 2])
        args = own, later, kb.TASKS[:1], (group, group), 'once'
        _, paid, result = runner.checkout(*args)
        self.assertEqual(result['cost'], 188)
        self.assertEqual(result['uses'], 96)
        with self.assertRaises(ValueError):
            runner.withdraw([], own)
        with self.assertRaises(ValueError):
            runner.withdraw([paid[0].without(1)], own)
        buy = runner.jr.purchase

        def mispriced(*args):
            head, steps = buy(*args)
            steps[0]['bytes'] -= 43
            return head, steps

        with patch.object(runner.jr, 'purchase', mispriced), self.assertRaises(ArithmeticError):
            runner.checkout(*args)

    def test_withdrawal_keeps_only_survivor_in_every_batch(self):
        received = []
        own = np.arange(20).reshape(10, 2)
        for k in (1, 2):
            tasks = ((0, 1 << k),)
            query = wire.encode(b'JG1Q', 1, tasks)
            offers = tuple(wire.encode(b'JG1A', 1, tasks, np.array([[k, j]])) for j in (5, 9))
            received.append(jg.Receiver(query, offers))
        one, none = runner.withdraw(received, own)
        self.assertEqual(wire.decode(one, b'JG1D')[2][10:].tolist(), [[1, 9], [2, 9]])
        self.assertEqual(none, wire.encode(b'JG1D', 1, (), own))

    def test_overlap_fails_before_fit(self):
        x = np.arange(830)[:, None]
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            runner.school(1, x, np.repeat(np.arange(10), 83), x[:1], np.zeros(1, int))

    def test_reallocation_counts_unique_multisets(self):
        schools = []
        for i, size in enumerate([1, 1, 3]):
            row = dict(arms=dict(jr=dict(count=size, after={'2': dict(hit=i*size), '3': dict(hit=2)})),
                       curve={'1': [i, 2], '3': [i*3, 2]})
            schools.append(dict(splits={'140': row}))
        expected = {'2': dict(actual=7, count=3, total=15, at_least=1),
                    '3': dict(actual=6, count=3, total=18, at_least=3)}
        self.assertEqual(runner.redistribute(schools, '140'), expected)
        self.assertEqual(REF['allocation'](schools, '140'), expected)

    def test_isolated_replay_and_reference_reject_tampering(self):
        x = np.random.default_rng(42).integers(0, 100, (860, 9))
        args = (100, x[:830], np.repeat(np.arange(10), 83), x[830:], np.arange(30)%10)
        actual = json.loads(json.dumps(runner.school(*args)))
        expected = REF['reconstruct'](*args)
        compare = REF['G']['compare']
        compare(actual, expected, 'synthetic')
        row = actual['splits']['200']
        a = row['arms']['jr']
        for target, key in [(a, 'cost'), (a['steps'][0], 'route'), (a['none'], 'head'),
                            (a['single'], 'head'), (a['after']['3'], 'hit'),
                            (row['jn']['reduced'], 'trace'), (row['curve'], '20')]:
            prior, target[key] = target[key], False
            with self.assertRaisesRegex(ValueError, key):
                compare(actual, expected, 'changed')
            target[key] = prior
        compare(actual, expected, 'restored')


if __name__ == '__main__':
    unittest.main()
