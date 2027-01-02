import importlib.util
import pathlib
import random
import unittest

spec = importlib.util.spec_from_file_location('rival', pathlib.Path(__file__).with_name('rival.py'))
rival = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rival)


def legal(p, bounds):
    a, b = p
    return 2 <= a <= bounds[0] and 2 <= b <= bounds[1] and (min(a, b) <= 5 or a % 4 == 0 or b % 4 == 0)


class RivalTests(unittest.TestCase):
    def test_valid_deterministic_with_irregular_domains(self):
        rng = random.Random(123)
        for A, B in ((32, 32), (33, 39), (101, 73), (4095, 4096)):
            used = set()
            history = []
            for i in range(12):
                point = rival.choose((A, B), history, used)
                self.assertEqual(point, rival.choose((A, B), history, set(reversed(sorted(used)))))
                self.assertTrue(legal(point, (A, B)))
                self.assertNotIn(point, used)
                used.add(point)
                history.append((point, rng.randint(-100, 100)))

    def test_one_remaining_and_exhaustion(self):
        bounds = (32, 32)
        all_points = {(a, b) for a in range(2, 33) for b in range(2, 33) if legal((a, b), bounds)}
        missing = (7, 28)
        self.assertEqual(missing, rival.choose(bounds, [], all_points - {missing}))
        with self.assertRaises(ValueError):
            rival.choose(bounds, [], all_points)

    def test_counterfactual_bisection_both_axes(self):
        for history, expected in [([((4, 20), 0), ((28, 20), 9)], (16, 20)),
                                  ([((20, 4), 0), ((20, 28), -9)], (20, 16))]:
            blocked = {p for p, _ in history} | {(2, 2)}
            self.assertEqual(expected, rival.choose((32, 32), history, blocked))

    def test_streams_find_both_sides_of_synthetic_effects(self):
        # Same fixed stream and policy for all response functions.  The bounds
        # rise across 120 questions, with one active probe in each block of 5.
        cases = [lambda a, b: int(a >= 37) * 100,
                 lambda a, b: int(b >= 41) * -80,
                 lambda a, b: int(a >= 37 and b >= 41) * 100,
                 lambda a, b: int(a >= 37) * 100 + int(b >= 41) * 70,
                 lambda a, b: a*b]
        for response in cases:
            history, used, results = [], set(), []
            for i in range(120):
                bounds = (32 + i, 32 + i)
                if i % 5 == 0:
                    p = rival.choose(bounds, history, used)
                    results.append(response(*p))
                else:
                    # Passive stream is deliberately confined to a narrow strip.
                    p = (4, 2 + i)
                    while p in used:
                        p = (p[0], p[1] + 1)
                    self.assertTrue(legal(p, bounds))
                used.add(p)
                history.append((p, response(*p)))
            self.assertEqual(24, len(results))
            self.assertGreater(len(set(results)), 1)
            if response is cases[2]:
                self.assertIn(100, results)
            if response is cases[3]:
                self.assertIn(170, results)


if __name__ == '__main__':
    unittest.main()
