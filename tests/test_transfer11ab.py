import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.temporary11ab import examine, offer


@unittest.skipIf(np is None, 'optional NumPy')
class TemporaryTest(unittest.TestCase):
    def test_change_input_without_overwriting_weights(self):
        x = np.zeros((4,10))
        x[:,7] = [-2., -.5, .5, 2.]
        p = np.array([[.2,.9],[.1,.8],[.9,.2],[.8,.1]])
        paths = [dict(kind='patch', source=0, column=7, low=-1., high=1., complement=False)]
        raw = json.dumps(paths)
        result = offer(paths, 2*p-1, p, x, 2)
        np.testing.assert_allclose(result[:,-1],[.9,.2,.8,.1])
        np.testing.assert_array_equal(result[:,:2],p)
        self.assertEqual(raw, json.dumps(paths))

    def test_query_withdrawal_and_restart(self):
        pool = np.random.default_rng(42).random((64,12))
        def reply(ids):
            return (pool[ids,6] >= .5).astype(int).tolist()
        full = examine(pool, reply)
        partial = examine(pool, reply, rounds=2)
        self.assertEqual(full, examine(pool, reply, saved=partial))
        revised = examine(pool, reply, omit=full[0][0])
        self.assertNotIn(full[0][0], revised[0])
        self.assertEqual(len(set(revised[0])),12)
        with self.assertRaises(ValueError):
            examine(pool, reply, saved=partial, omit=full[0][0])
