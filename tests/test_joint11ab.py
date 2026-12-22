"""Mechanisms, dependency windows and validation separated from sealed cases."""
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    from vibeweights.development11ab import regions, apply, zone, dependencies
    from vibeweights.lesson11ab import tokens, Reader, ask, question
    from vibeweights.pack11ab import store, restore, release
    from trial_joint11ab import course, teach


@unittest.skipIf(np is None, 'optional NumPy')
class JointTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(42)
        self.x = self.rng.normal(size=(192, 10))
        self.p = self.rng.uniform(.01, .99, (192, 4))
        self.y = (self.p[:,3] >= .5) ^ (abs(self.x[:,7]) < .7)

    def test_two_unknown_cuts_and_prior_choice(self):
        patch, feature = regions(self.x, self.p, self.y, True)
        self.assertEqual(patch['source'], 3)
        self.assertEqual(patch['column'], 7)
        self.assertEqual(dependencies(patch, 2), [3])
        self.assertTrue(np.all(zone(self.x, patch) == (abs(self.x[:,7]) < .7)))
        s = 2*self.p-1
        np.testing.assert_array_equal(apply(patch, s, self.x, 2) >= .5, self.y)
        with self.assertRaises(ValueError):
            apply(feature, s[:, :3], self.x, 2)
        control = regions(self.x, self.p, self.y, False)[0]
        self.assertTrue(control['high'] is None or control['low'] is None)
        self.assertFalse(np.array_equal(apply(control, s, self.x, 2) >= .5, self.y))

    def test_equal_values_cannot_create_a_cut(self):
        self.assertEqual(regions(self.x*0, self.p, self.y, True), [])

    def test_growing_reader_and_unseen_form(self):
        first = 'Garten. Bitte wende.'
        late = 'Für Garten gilt: wende.'
        self.assertEqual(tokens(first), tokens(late))
        r = Reader()
        r.learn(first, self.p, self.p[:,1] >= .5)
        self.assertEqual(r.risk(late, 4).argmin(), 1)
        self.assertEqual(r.risk(first, 5)[4], .5)
        np.testing.assert_array_equal(r.risk(late, 5), Reader(r.state()).risk(first, 5))
        with self.assertRaises(ValueError):
            r.risk(first, 3)

    def test_two_calls_precede_learning(self):
        calls = []
        def answers(ids):
            calls.append(ids)
            return self.y[ids].tolist()
        _, ids, _, _ = ask(np.full(4,.5), self.p[:68], answers, 'dream', [])
        self.assertEqual(calls, [ids[:2], ids[2:]])
        self.assertEqual(len(set(ids)), 4)
        self.assertGreaterEqual(min(ids), 4)
        self.assertEqual(question(np.array([[.4,.4],[.01,.99],[.9,.8]]), np.zeros(2), [], 1), [1])

    def test_no_checkpoint_mix(self):
        packet = {0:(self.p[:156], self.y[:156], 'Garten wende', 'Küche wende')}
        a, snap = teach(2, packet, 'dream')
        self.assertEqual(teach(2, {}, 'dream', saved=snap)[0], a)
        for value in [(snap[0]+' ',snap[1]),(snap[0], 'bad')]:
            with self.assertRaises(ValueError):
                teach(2, {}, 'dream', saved=value)
        with self.assertRaises(ValueError):
            teach(2, {}, 'random', saved=snap)

    def test_schedule(self):
        worlds = [w for w, _, _ in course(11521)]
        self.assertEqual(len(worlds),144)
        self.assertEqual(len(set(worlds[8:-8])),10)
        self.assertFalse(set(worlds[:8]) & set(worlds[8:-8]))

    def test_roundtrip_odd_width_and_archive(self):
        w = self.rng.normal(size=(33,3))
        paths = [dict(kind='short', ids=[], model=dict(w=w.tolist()))]
        for bits in (4,8):
            packed, size = store(paths, bits)
            result = restore(packed)
            self.assertLess(size, w.nbytes)
            self.assertEqual(paths[0]['model']['w'], w.tolist())
            err = abs(w-np.asarray(result[0]['model']['w']))
            self.assertLessEqual(err.max(), abs(w).max()/(2**bits-2)+1.e-12)
            packed[0]['model']['packed'][-1] = '00'
            with self.assertRaises(ValueError):
                restore(packed)

    def test_independent_release_can_veto(self):
        v = np.ones(3)
        options = [np.array([1.,0.,1.]), v]
        self.assertEqual(release(v, options, lambda ids:v[ids], [0], [1]), (0,1))
        with self.assertRaises(ValueError):
            release(v, options, lambda ids:v[ids], [0], [0])
