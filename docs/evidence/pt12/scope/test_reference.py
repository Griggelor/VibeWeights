import unittest

from reference import choose


class ReferenceTests(unittest.TestCase):
    def test_contract_determinism_and_both_axes(self):
        for limit in (32, 128, 512, 1024, 2048, 4096):
            history, blocked = [], set()
            directions = set()
            for _ in range(24):
                pair = choose(limit, history, blocked)
                self.assertEqual(pair, choose(limit, history, set(reversed(sorted(blocked)))))
                self.assertNotIn(pair, blocked)
                a, b = pair
                self.assertTrue((6 <= a <= limit and 2 <= b <= 5) or
                                (2 <= a <= 5 and 6 <= b <= limit))
                directions.add(a > b)
                blocked.add(pair)
                history.append((pair, 0))
            self.assertEqual(directions, {True, False})
            self.assertGreaterEqual(len({max(p) for p, _ in history}), 8)

    def test_step_localization_and_interval_discovery(self):
        for axis in (0, 1):
            for kind in ('step', 'scaled', 'bulk', 'interval'):
                history, blocked = [], set()
                for _ in range(24):
                    pair = choose(128, history, blocked)
                    x, small = (pair[0], pair[1]) if pair[0] > pair[1] else (pair[1], pair[0])
                    active = (pair[0] > pair[1]) == (axis == 0)
                    value = 0
                    if active:
                        if kind == 'step': value = 9 if x >= 70 else 0
                        if kind == 'scaled': value = 3 * small if x >= 70 else 0
                        if kind == 'bulk': value = (x // 40) * small
                        if kind == 'interval': value = 8 if 40 <= x <= 80 else 0
                    blocked.add(pair)
                    history.append((pair, value))
                active_x = [max(p) for p, v in history if v]
                self.assertTrue(active_x, (axis, kind, history))
                if kind in ('step', 'scaled'):
                    xs = [max(p) for p, _ in history if (p[0] > p[1]) == (axis == 0)]
                    self.assertTrue(any(60 <= x < 70 for x in xs), xs)
                    self.assertTrue(any  (70 <= x <= 80 for x in xs), xs)

    def test_blocked_includes_non_history_and_exact_orientation(self):
        blocked = {(128, n) for n in range(2, 6)}
        pair = choose(128, [], blocked)
        self.assertNotIn(pair, blocked)
        self.assertNotEqual(pair, (128, 2))
        self.assertEqual(choose(32, [], {(32, 2)}), (2, 32))

    def test_exhaustion(self):
        used = {(x, s) for x in range(6, 33) for s in range(2, 6)}
        used |= {(s, x) for x in range(6, 33) for s in range(2, 6)}
        with self.assertRaises(ValueError):
            choose(32, [], used)


if __name__ == '__main__':
    unittest.main()
