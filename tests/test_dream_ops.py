"""Scalar references over input strings, independent of packed transforms."""
from itertools import product
import random
import unittest

from vibeweights.dream_ops import OPS, apply, basis


ROWS = tuple(f'{i:06b}' for i in range(64))
FULL = 2**64 - 1
A, B = random.Random(7).getrandbits(64), random.Random(5).getrandbits(64)


def bit(a, x):
    return (a >> int(x, 2)) & 1


def table(f):
    return sum(int(f(x)) << i for i, x in enumerate(ROWS))


class Choices:
    """Drive every possible sequence of Fisher-Yates choices."""
    def __init__(self, draws):
        self.draws = iter(draws)

    def randrange(self, stop):
        value = next(self.draws)
        assert 0 <= value < stop
        return value


class DreamOpsTest(unittest.TestCase):
    def test_basis_and_boolean(self):
        self.assertEqual(len(basis()), 6)
        for i, mask in enumerate(basis()):
            self.assertEqual(mask, table(lambda x: x[i]))
        rng = random.Random(8)
        for op, f in [('negate', lambda a, b: not a), ('and', lambda a, b: a and b),
                      ('or', lambda a, b: a or b), ('xor', lambda a, b: a != b)]:
            self.assertEqual(apply(op, A, B, rng), table(lambda x: f(bit(A, x), bit(B, x))))

    def test_every_permutation(self):
        seen = set()
        for draws in product(*(range(n) for n in range(6, 1, -1))):
            mapped = tuple(apply('permute', m, 0, Choices(draws)) for m in basis())
            self.assertCountEqual(mapped, basis())
            order = tuple(basis().index(m) for m in mapped)
            seen.add(order)
            expected = table(lambda x: bit(A, ''.join(x[i] for i in order)))
            self.assertEqual(apply('permute', A, B, Choices(draws)), expected)
        self.assertEqual(len(seen), 720)

    def test_coordinate_operations(self):
        expected = {
            'branch': {table(lambda x: bit(A if x[j] == '1' else B, x)) for j in range(6)},
            'majority': {table(lambda x: bit(A, x) + bit(B, x) + int(x[j]) >= 2)
                         for j in range(6)},
            'flip': {table(lambda x: bit(A, x[:j] + str(1-int(x[j])) + x[j+1:]))
                     for j in range(6)},
        }
        for op, outputs in expected.items():
            rng = random.Random(109)
            self.assertEqual({apply(op, A, B, rng) for _ in range(128)}, outputs)

    def test_simplify_freezes_an_active_coordinate(self):
        rng = random.Random(27)
        for a in (0, FULL):
            self.assertEqual(apply('simplify', a, B, rng), a)
        for a in (*basis(), A, B, 1, 1 << 63):
            frozen = {table(lambda x: bit(a, x[:j] + value + x[j+1:]))
                      for j in range(6) for value in '01'} - {a}
            self.assertEqual({apply('simplify', a, B, rng) for _ in range(256)}, frozen)

    def test_fresh_group_rules(self):
        for seed in range(128):
            for op in ('threshold', 'count'):
                rng = random.Random(seed)
                size = rng.randint(2, 6)
                group = rng.sample(range(6), size)
                k = rng.randint(int(op == 'threshold'), size)
                def rule(x):
                    ones = sum(int(x[j]) for j in group)
                    return ones >= k if op == 'threshold' else ones == k
                expected = table(rule)
                for a, b in ((A, B), (0, FULL)):
                    self.assertEqual(apply(op, a, b, random.Random(seed)), expected)

    def test_replay_domain_and_global_rng_isolation(self):
        self.assertIsInstance(OPS, tuple)
        self.assertEqual(len(set(OPS)), len(OPS))
        before = random.getstate()
        rng = random.Random(789)
        for op in OPS:
            self.assertIsInstance(op, str)
            for _ in range(32):
                a, b = rng.getrandbits(64), rng.getrandbits(64)
                replay = random.Random(0)
                replay.setstate(rng.getstate())
                result = apply(op, a, b, rng)
                self.assertIs(type(result), int)
                self.assertTrue(0 <= result <= FULL)
                self.assertEqual(result, apply(op, a, b, replay))
                if op == 'mutate':
                    self.assertEqual((result ^ a).bit_count(), 1)
        self.assertEqual(random.getstate(), before)

    def test_reject_invalid_before_random_draw(self):
        rng = random.Random(3)
        state = rng.getstate()
        for bad in (-1, 2**64, False, 0.0, None):
            for a, b in ((bad, A), (A, bad)):
                with self.assertRaises(ValueError):
                    apply('mutate', a, b, rng)
        with self.assertRaises(ValueError):
            apply('unknown', A, B, rng)
        self.assertEqual(state, rng.getstate())
