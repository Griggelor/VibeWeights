"""Small independent checks on causality, restoration and silent expansion."""
from pathlib import Path
import sys
import unittest

try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipIf(np is None, 'numpy unavailable')
class Retention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
        import trial_memory11u as memory
        import trial_neural11u as neural
        cls.m, cls.n = memory, neural

    def setUp(self):
        self.parent = self.m.Model(49)
        rng = np.random.default_rng(9)
        self.stream = [(rng.normal(size=(8, 7)), rng.integers(2, size=(8, 2))) for _ in range(12)]
        self.marks = [('hidden', i) for i in range(len(self.stream))]

    def test_silent_initialization_and_context_removal(self):
        for growth in (0, 4, 12):
            net = self.n.attach(self.parent, 3, growth)
            x, y = self.stream[2]
            z = self.n.features(x, self.stream[:2])
            np.testing.assert_allclose(net.predict(z), self.parent.predict(x), atol=1e-12, rtol=0)
            net.train(z, y, np.zeros_like(y))
            reset = self.n.revert(net, self.n.attach(self.parent, 3, growth), 32, 'context')
            np.testing.assert_array_equal(reset.predict(z), net.predict(self.n.features(x, [])))

    def test_prequential_and_no_boundary_signal(self):
        archive = self.m.Archive('all', None)
        for j in range(3):
            archive.consider(j, self.m.Model(30+j), self.stream[j], 1)
        def run(rows, marks):
            return self.m.route(self.parent, archive, rows, marks, {}, 'adaptive')[0]
        changed = list(self.stream)
        x, y = changed[6]
        changed[6] = (x, 1-y)
        a = self.m.json.loads(run(self.stream, self.marks))
        b = self.m.json.loads(run(changed, self.marks))
        self.assertEqual(a[3][:7], b[3][:7])
        self.assertEqual(run(self.stream, self.marks), run(self.stream, [('other', 0)]*12))

    def test_resumption_and_rejected_retraction_from_dirty_state(self):
        for module, name, mode in ((self.m, 'learn', 'adaptive'), (self.n, 'fit', 'own')):
            fun = getattr(module, name)
            extra = dict(export=True) if name == 'fit' else {}
            args = 9, self.parent, self.stream, 'root', mode
            first = fun(*args, stop=3, **extra)[2]
            self.assertEqual(fun(*args, **extra)[2], fun(*args, start=first, **extra)[2])
            self.assertEqual(fun(*args, omit=4, **extra)[2],
                             fun(*args, start=first, omit=4, **extra)[2])
            with self.assertRaises(ValueError):
                fun(*args, start=first, omit=2)
            with self.assertRaises(ValueError):
                fun(*args, start=(first[0]+' ', first[1]))

    def test_archive_has_no_aliases_and_limits_are_experimental(self):
        for limit in (2, None):
            a = self.m.Archive('all', limit)
            for i, block in enumerate(self.stream):
                a.consider(i, self.parent, block, 8)
            self.assertEqual(len(a.entries), limit or len(self.stream))
            stored = a.state()
            self.parent.params['w1'] += .1
            self.assertEqual(stored, a.state())
            self.assertEqual(self.m.Archive.restore(stored).state(), stored)

    def test_learned_history_gradient_and_restoration(self):
        from vibeweights.context11u import Context
        net = Context(self.n.attach(self.parent, 3))
        x, y = self.stream[3]
        history = self.stream[:3]
        net.params['w1'][7:] = np.random.default_rng(42).normal(0., .1, size=(16, net.width))
        net.params['encoder'][:] = .04
        def evaluate():
            return net._loss_and_grads((x, history), y, np.zeros_like(y))
        analytic = evaluate()[1]['encoder']
        for index in np.ndindex(analytic.shape):
            p = net.params['encoder']
            old = p[index]
            p[index] = old+1e-5
            above = evaluate()[0]
            p[index] = old-1e-5
            below = evaluate()[0]
            p[index] = old
            self.assertAlmostEqual(analytic[index], (above-below)/2e-5, places=7)
        net.train((x, history), y, np.zeros_like(y))
        self.assertEqual(net.state(), Context.restore(net.state()).state())
        self.assertTrue(np.all(net._loss_and_grads((x, []), y, np.zeros_like(y))[1]['encoder'] == 0))
