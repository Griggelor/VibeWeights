import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.neural11r import Model
    from vibeweights.retention11x import observations, recover, share


@unittest.skipIf(np is None, 'optional NumPy')
class RetentionTest(unittest.TestCase):
    def test_share_is_private_and_reports_individuals(self):
        pool = [Model(3), Model(3), Model(3)]
        xy = np.zeros((4, 7)), np.ones((4, 2))
        records = [dict(cue=xy, ordinary=xy, rare=xy)]*2
        packed, info, before, after = share(pool, records)
        self.assertEqual(before, after)
        self.assertEqual(info['copies'], [1]*5)
        self.assertEqual(len(after['individual'][0]), 3)
        self.assertFalse(np.shares_memory(packed[0].params['w2'], pool[0].params['w2']))

    def test_shifted_guards_select_correct_full_expert(self):
        models = [Model(1), Model(2)]
        for model in models:
            for arr in model.params.values():
                arr.fill(0.)
        models[0].params['bc'].fill(-10.)
        models[1].params['bc'].fill(10.)
        xy = np.zeros((4, 7)), np.ones((4, 2))
        records = [dict(cue=xy, ordinary=xy, rare=xy)]
        self.assertEqual(recover(models, records, 1), [1])
        self.assertEqual(observations([models[1]], records)['individual'][0][0], [1]*4)
        with self.assertRaises(ValueError):
            recover(models, records, 0)


if __name__ == '__main__':
    unittest.main()
