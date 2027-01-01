import json
import unittest
from vibeweights import compose12 as c


class ComposeTest(unittest.TestCase):
    def setUp(self):
        self.pairs = [(str(i), str((i * 7) % 17 + 1)) for i in range(1, 25)]

    def check_rule(self, fn):
        rows = [(a, b, str(fn(int(a), int(b)))) for a, b in self.pairs]
        model = c.learn(rows)
        self.assertTrue(c.valid(model))
        model = json.loads(json.dumps(model))
        for a, b in [('31', '8'), ('2', '39'), ('0', '0')]:
            self.assertEqual(c.predict(model, a, b), str(fn(int(a), int(b))))

    def test_rules(self):
        for fn in (lambda a,b:a*b, lambda a,b:a*a+b,
                   lambda a,b:abs(a-b), lambda a,b:3*a+b):
            with self.subTest(fn=fn): self.check_rule(fn)

    def test_abstain_and_duplicates(self):
        self.assertIsNone(c.learn([(a,b,str(int(a)**3+int(b)**3)) for a,b in self.pairs]))
        rows = [(a,b,str(int(a)*int(b))) for a,b in self.pairs[:7]]
        self.assertIsNone(c.learn(rows * 5))
        rows = [(a,b,str(int(a)*int(b))) for a,b in self.pairs]
        self.assertIsNone(c.learn(rows + [(rows[0][0], rows[0][1], '0')]))
        self.assertFalse(c.valid(None))
        self.assertFalse(c.valid({'expression':['evil','a','b'], 'examples': 24}))
        self.assertIsNone(c.predict(None, '1', '2'))
        self.assertIsNone(c.predict(c.learn(rows), '01', '2'))

    def test_long_operands(self):
        rows = [(a,b,str(int(a)*int(b))) for a,b in self.pairs]
        model = c.learn(rows)
        # Above Python's default maximum decimal conversion length.
        number = '9' * 5000
        self.assertEqual(c.predict(model, number, '2'), '1' + '9' * 4999 + '8')
        samples = [(str(i), '9' * 5000, '9' * 5000) for i in range(1, 9)]
        self.assertIsNone(c.learn(samples))  # no variation in b


if __name__ == '__main__': unittest.main()
