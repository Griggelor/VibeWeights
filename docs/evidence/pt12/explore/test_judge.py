"""Contract tests for the standalone scoring panel, without learner imports."""
import unittest

if __package__:
    from .judge import answer, checks, exam
else:
    from judge import answer, checks, exam


class PanelTests(unittest.TestCase):
    def test_numeric_oracle(self):
        for x, expected in (
            (('12', '8'), '20 96 40 728 152 52 108 12'),
            (('4', '17'), '21 68 42 257 33 46 72 17'),
            (('99', '99'), '198 9801 396 6039 9900 495 9900 99'),
        ):
            self.assertEqual([answer(k, x) for k in range(8)], expected.split())

    def test_text_oracle(self):
        for x, expected in (
            (('oak', 'fox'), 'oakfox foxoak of oaox kao oak'),
            (('cat', 'apple'), 'catapple applecat ca cale tac apple'),
            (('lemon', 'pear'), 'lemonpear pearlemon lp lear nomel lemon'),
        ):
            self.assertEqual([answer(k, x) for k in range(8, 14)], expected.split())

    def test_reject_unknown_tasks(self):
        for bad in (-1, 14, True, 2.5):
            for fn in (checks, exam, lambda k: answer(k, ('1', '2'))):
                with self.assertRaises(ValueError):
                    fn(bad)

    def test_panels(self):
        for tasks, key in ((range(8), int), (range(8, 14), len)):
            first = tasks[0]
            self.assertTrue(set(checks(first)).isdisjoint(exam(first)))
            for fn, n in ((checks, 10), (exam, 36)):
                rows = fn(first)
                self.assertEqual(len(rows), n)
                self.assertEqual(len(set(rows)), n)
                self.assertEqual(sum(key(a) > key(b) for a, b in rows), n // 2)
                self.assertEqual(sum(key(a) < key(b) for a, b in rows), n // 2)
                for k in tasks:
                    self.assertEqual(fn(k), rows)
                # No pair of task definitions is indistinguishable on this panel.
                self.assertEqual(len({tuple(answer(k, x) for x in rows)
                                      for k in tasks}), len(tasks))
                rows.clear()
                self.assertEqual(len(fn(first)), n)

    def test_numeric_holdout(self):
        reserved = set('23 52 47 93 64 38 85 71 36 29 57 82 34 62'.split())
        for a, b in checks(0) + exam(0):
            for s in (a, b):
                self.assertRegex(s, r'^[1-9][0-9]?$')
            self.assertNotIn(a + b, reserved)
        self.assertEqual(sum(max(int(a), int(b)) > 9 for a, b in exam(0)), 18)

    def test_word_holdout(self):
        reserved = set(('rain sky sun light leaf tree trees note paper blue jay '
                        'door doors bell map stone chair wood sand sandy hill air '
                        'plane moon star stars cup board red bird table top').split())
        words = [s for row in checks(8) + exam(8) for s in row]
        self.assertTrue(reserved.isdisjoint(words))
        self.assertEqual(len(set(words)), len(words))
        for word in words:
            self.assertRegex(word, r'^[a-z]{3,10}$')


if __name__ == '__main__':
    unittest.main()
