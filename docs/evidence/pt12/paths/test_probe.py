import unittest
import adapt_probe as a
import study_paths as s
from vibeweights import paths12 as p


class ProbeTest(unittest.TestCase):
    def test_matched_warmup_and_normal(self):
        keys = [format(i, '06b') for i in range(32)]
        streams = [[float(((i * (j+1)) % 11) - 5) for i in range(24)] for j in range(4)]
        judge = lambda x: int(x[1] == '1')
        control, qs = s.course(keys[:24], keys[24:], streams, judge, s.ZERO)
        for policy in ('normal', 'winner', 'confidence', 'local'):
            states, asked = a.course(keys[:24], keys[24:], streams, judge, s.ZERO, policy)
            self.assertEqual(asked[:6], qs[:6])
            self.assertEqual(len(asked), len(set(asked)))
            self.assertLessEqual(len(asked), 12)
            if policy == 'normal':
                self.assertEqual(asked, qs)
                self.assertEqual(states, control)

    def test_invalid_policy(self):
        keys = [format(i, '06b') for i in range(32)]
        with self.assertRaises(ValueError):
            a.Probe(keys[:24], keys[24:], [], s.ZERO, question_policy='bad')

if __name__ == '__main__':
    unittest.main()
