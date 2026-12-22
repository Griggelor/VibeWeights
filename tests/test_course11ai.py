"""Small courses exercise restart and withdrawal without downloading media."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.course11ai import pack, same, teach, lessons, withdraw, transfer


@unittest.skipIf(np is None, 'optional NumPy')
class CourseTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(98)
        self.d = {k:(pack(rng.normal(size=(128,9))), np.arange(128)%n)
                  for k,n in [('flower',5),('film',11)]}
        self.plan = lessons(67, self.d)

    def test_schedule_restart_and_budget(self):
        a, s = teach(67, self.d, self.plan, self.d, restart=True)
        b, t = teach(67, self.d, self.plan, self.d, block=True)
        self.assertTrue(all(same(a[c], b[c]) for c in a))
        self.assertEqual(s['steps'], 1024)
        self.assertEqual(t['steps'], 1024)
        self.assertEqual(t['curve'][2][2], None)
        self.assertEqual(t['curve'][2][1], t['curve'][4][1])
        self.assertEqual(s['unchanged'], 127*128)
        self.assertEqual(transfer(67, a, b, self.d, self.d)['film']['named'],
                         transfer(67, a, b, self.d, self.d)['film']['shuffled'])

    def test_common_weights_and_independent_replay(self):
        a, _ = teach(67, self.d, self.plan, shared=True)
        b, s = teach(67, self.d, self.plan, shared=True, restart=True)
        self.assertIs(a['flower'], a['film'])
        self.assertTrue(same(a['flower'], b['flower']))
        self.assertEqual(s['steps'], 1024)
        self.assertEqual(len(b['film'].x), 128)

    def test_linked_source(self):
        plan, removed = withdraw(self.plan, [i//3 for i in range(128)], 1)
        self.assertEqual(removed, [3,4,5])
        self.assertFalse(set(sum(plan['film'], [])) & set(removed))
        self.assertEqual(len(sum(self.plan['film'], [])), 128)
        self.assertEqual(self.plan['flower'], plan['flower'])
        with self.assertRaises(ValueError):
            withdraw(self.plan, list(range(128)), 1)

    def test_per_sample_scale(self):
        a = np.arange(10)[None,:]
        self.assertTrue(np.array_equal(pack(a)[0], pack(np.vstack((a, a*11)))[0]))
        self.assertTrue((pack(a)[0,10:] == 0).all())
        with self.assertRaises(ValueError):
            lessons(1, {c:(np.zeros((2,12)),None) for c in self.d})
