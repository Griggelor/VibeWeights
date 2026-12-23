import json
import unittest
from unittest import mock

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.probe11ao import probe
    from vibeweights.self11am import Routes


@unittest.skipIf(np is None, 'optional NumPy')
class ProbeTests(unittest.TestCase):
    def data(self):
        rng = np.random.default_rng(42)
        centers = np.eye(6, 512) * 4
        def split(n):
            labels = np.repeat(np.arange(6), n)
            return [(centers[labels] + rng.normal(0, .01, (len(labels), 512)), labels.copy())
                    for _ in range(3)]
        return split(16), split(32)

    def test_counts_json_and_frozen_routes(self):
        support, test = self.data()
        net = Routes('private', 5)
        net.arrange(0)
        before = net.save()
        result = probe(net, support, test)
        self.assertEqual(net.save(), before)
        json.dumps(result, allow_nan=False)
        self.assertEqual(set(result), {'hidden', 'output', 'raw'})
        for value in result.values():
            self.assertEqual(set(value), {'ridge', 'retrieval', 'cross'})
            for hits in value.values():
                self.assertEqual(len(hits), 3)
                self.assertTrue(all(type(v) is int and 0 <= v <= 192 for v in hits))
            self.assertEqual(value['cross'][0], 0)
        self.assertEqual(result['raw']['ridge'], [192] * 3)
        self.assertEqual(result['raw']['retrieval'], [192] * 3)
        self.assertEqual(result['raw']['cross'], [0, 192, 192])

    def test_test_labels_only_score_and_support_prefix_only(self):
        support, test = self.data()
        net = Routes('private', 2)
        net.arrange(0)
        original = probe(net, support, test)
        altered = [(x.copy(), y.copy()) for x, y in support]
        for x, y in altered:
            for k in range(6):
                x[np.flatnonzero(y == k)[3:]] = 10000
        self.assertEqual(original, probe(net, altered, test))
        # Label permutations change scoring, but cannot change the predicted
        # classes or neighbors: intercept the scoring-independent helpers.
        changed = [(x, (y + 1) % 6) for x, y in test]
        with mock.patch('vibeweights.probe11ao._ridge', wraps=__import__(
                'vibeweights.probe11ao', fromlist=['_ridge'])._ridge) as fit:
            probe(net, test=changed, support=support)
            self.assertEqual(fit.call_count, 15)
            for call in fit.call_args_list:
                self.assertEqual(call.args[0].shape[0], 18)
        self.assertEqual(probe(net, altered, changed)['raw']['ridge'], [0] * 3)
        self.assertEqual(probe(net, altered, changed)['raw']['retrieval'], [192] * 3)

    def test_reject_insufficient_support(self):
        support, test = self.data()
        support[0] = (support[0][0][:2], support[0][1][:2])
        with self.assertRaises(ValueError):
            probe(Routes('private', 0), support, test)


if __name__ == '__main__':
    unittest.main()
