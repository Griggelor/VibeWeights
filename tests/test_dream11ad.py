import copy
import json
import unittest

try:
    import numpy as np
    from vibeweights.dream11ad import inspect
except ImportError:
    np = None


@unittest.skipIf(np is None, 'NumPy unavailable')
class DreamDiagnosticTest(unittest.TestCase):
    def setUp(self):
        def patch(source, complement):
            return dict(kind='patch', source=source, column=0, low=None,
                        high=None, complement=complement)
        self.state = dict(paths=[patch(0, True), patch(0, True), patch(2, False)],
                          reader={'a': [0, 0, 0, -9], 'b': [0, 0, 0, -9],
                                  'a b': [0, 0, 0, -9]}, last=4)
        self.calls = []

    def draw(self, task, n, key):
        self.calls.append((task, n, key))
        rng = np.random.default_rng(sum(map(ord, key)) + 73*int(task))
        x = rng.normal(size=(n, 10))
        old = (1/(1+np.exp(-x[:, :1])))
        y = (old[:, 0] >= .5).astype(int)
        if task == 2:
            y = 1-y
        return x, old, y

    def test_isolated_panels_and_reachability(self):
        before = copy.deepcopy(self.state)
        result = inspect(self.state, [0, 1, 2], self.draw, [(2, 'a b')])
        self.assertEqual(self.state, before)
        self.assertEqual(result['pair'], [0, 1])
        self.assertEqual(result['exposure']['downstream_paths'], [2])
        self.assertEqual(result['panels']['language'][0]['choice'], 3)
        self.assertTrue(result['panels']['language'][0]['exposed'])
        self.assertEqual([x['n'] for x in result['panels']['birth']], [64, 64])
        self.assertEqual(result['panels']['downstream'][0]['n'], 32)
        self.assertEqual(result['panels']['language'][0]['n'], 32)
        self.assertEqual(self.calls[0], (0, 192, 'fit'))
        self.assertEqual(len({v[2] for v in self.calls}), len(self.calls))
        for group in result['panels'].values():
            for v in group:
                self.assertEqual(v['merged'], v['original'] - v['lost'] + v['gained'])
        json.dumps(result, allow_nan=False)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            inspect(self.state, [0], self.draw, [])


if __name__ == '__main__':
    unittest.main()
