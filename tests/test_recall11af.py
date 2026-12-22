"""Private evidence, ambiguity and protected observer contracts."""
import copy
import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    from teach11af import curriculum, TURNS, paid, lesson, TARGETS
    from vibeweights.recall11af import Reader, pick, consult, hypotheses, estimate, observe
    from vibeweights.lesson11ab import tokens
    from bridge11af import clips, channels, Projector


@unittest.skipIf(np is None, 'optional NumPy')
class TestRecall(unittest.TestCase):
    def test_revision_and_unseen_routes(self):
        rows = {}
        x = np.tile([0., 1.], (16, 1))
        observe(rows, 'Hof drehe', x, np.zeros(16))
        key = tokens('Hof drehe')[2]
        self.assertEqual(pick(estimate(rows[key], 2)), 0)
        self.assertEqual(estimate(rows[key], 3)[2], .25)
        observe(rows, 'Bitte drehe. Ort Hof', x, np.ones(16))
        self.assertEqual(pick(estimate(rows[key], 2)), 1)
        self.assertEqual(rows[key]['seen'], 32)
        with self.assertRaises(ValueError):
            observe(rows, 'Hof drehe', x[:, :1], np.ones(16))
        with self.assertRaises(ValueError):
            observe(rows, 'Hof drehe', x, np.full(16, 2))

    def test_ambiguity_fallback_and_questions(self):
        rows = {}
        x = np.tile([0., 1.], (16, 1))
        for word, label in [('Hof', 1), ('Berg', 0)]:
            observe(rows, word+' drehe', x, np.full(16, label))
        reader = Reader({'drehe hof':[-.1, .2]})
        loss = hypotheses(rows, reader, 'Anderswo drehe', 2)
        self.assertEqual(loss.shape, (2, 2))
        np.testing.assert_array_equal(hypotheses(rows, reader, 'Tal wende', 2)[0],
                                      reader.risk('Tal wende', 2))
        pool = np.zeros((64, 2))
        pool[20:30, 1] = 1.
        clone = copy.deepcopy(rows)
        for mode in ('active', 'fixed', 'random'):
            reply, log = paid(pool[:, 1])
            i, ids, flag = consult(loss, pool, reply, mode, 420)
            self.assertEqual(ids, log)
            self.assertEqual(len(set(ids)), 4)
            if mode == 'active':
                self.assertEqual(i, 1)
                self.assertGreaterEqual(min(ids), 20)
        self.assertEqual(rows, clone)

    def test_only_paid_copies_reach_observer(self):
        rng = np.random.default_rng(882)
        x, p, y = rng.normal(size=(272, 10)), rng.random((272, 8)), rng.integers(2, size=272)
        for k in (0, 5):
            seen = []
            def observer(check, label, guard, gy):
                np.testing.assert_array_equal(label, y[64:80])
                seen.append(check.shape[0])
                check[:] = label[:] = 0
                if k == 5:
                    np.testing.assert_array_equal(gy, y[240:])
                    guard[:] = gy[:] = 0
                else:
                    self.assertIsNone(guard)
            normal = dict(reader={}, paths=[], last=-1)
            watched = copy.deepcopy(normal)
            args = ('fixed' if k == 0 else 'active', 42, k, 'Hof drehe', x, p, [])
            a = lesson(normal, *args, paid(y)[0])
            b = lesson(watched, *args, paid(y)[0], observe=observer)
            self.assertEqual(a, b)
            self.assertEqual(normal, watched)
            self.assertEqual(seen, [16])

    def test_course_is_disjoint_and_reproducible(self):
        xs = list(curriculum(899))
        self.assertEqual(xs, list(curriculum(899)))
        self.assertEqual(len(xs), TURNS[-1])
        self.assertFalse(set(TARGETS).intersection(xs))
        self.assertEqual(set(xs[:96]), set(range(12)))
        self.assertTrue(set(range(44, 60)) <= set(xs))
        self.assertLess(max(i for i, t in enumerate(xs) if 16 <= t < 20),
                        min(i for i, t in enumerate(xs) if 36 <= t < 40))

    def test_rgb_control_preserves_the_middle_frame(self):
        rng = np.random.default_rng(5789)
        z = rng.uniform(-3, 3, (64, 3))
        model = Projector(encoder=channels, ridge=.01).fit(clips(z, rng), z)
        test = rng.uniform(-2, 2, (32, 3))
        frames = clips(test, rng)
        self.assertLess(np.abs(model.transform(frames)-test).mean(), .03)
        self.assertGreater(np.abs(model.transform(frames[:, ::-1])-test).mean(), 1.)
        np.testing.assert_array_equal(frames[:, 1], frames[:, ::-1][:, 1])
