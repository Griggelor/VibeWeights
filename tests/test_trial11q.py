"""Contracts not covered by the individual learner and task tests."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.diagnosis11q import Archive, family
from vibeweights.curiosity11q import Value

try:
    import numpy as np
    from trial_neural11q import Network, inputs, checkpoint, restore, schedule
    from trial_inquiry11q import stream, lesson
except ImportError as exc:
    if exc.name != 'numpy':
        raise
    np = None


class Base:
    def step(self, x):
        a, b, old, sign, size, _ = x
        return old + int(a >= b)*sign*size, int(a >= b)


class Alternatives(unittest.TestCase):
    def test_untrusted_cue_can_be_overruled_without_deletion(self):
        archive = Archive(Base(), None)
        x = (18, 12, 9, -1, 5, 10, 8)
        cue = x, (1, 1)
        self.assertNotEqual(archive.choose(cue, []), 0)
        self.assertEqual(archive.choose(cue, [(x, (0, 1))]), 0)
        self.assertEqual(len(archive.scores(cue, [(x, (0, 1))])), len(archive.rules))
        for name in ('local', 'recall', 'turn', 'expand'):
            i = archive.choose(cue, [], name)
            self.assertNotEqual(family(archive.rules[i]), name)

    def test_simulation_and_duplicate_confirmations(self):
        a = Archive(Base(), None)
        v = Value()
        cue = (19, 10, 9, -1, 6, 11, 8), (1, 1)
        before = v.state(), a.scores(cue, [])
        a.question(cue, [], 'value', 5, v, lambda x: True)
        self.assertEqual(before, (v.state(), a.scores(cue, [])))
        self.assertEqual(a.scores(cue, [cue]), a.scores(cue, [cue]*3))


@unittest.skipIf(np is None, 'NumPy is not installed')
class Trials(unittest.TestCase):
    def test_checkpoint_bound_to_context(self):
        data, seal = checkpoint(Network(9, 2, 1), ['A'])
        for value, ctx in [(data+' ', ['A']), (data, ['B'])]:
            with self.assertRaises((ValueError, RuntimeError, AssertionError)):
                restore(value, seal, ctx)

    def test_replay_budget_and_training_removal(self):
        a = np.array(list(schedule(7, 2)))
        b = np.array(list(schedule(7, 2, replay=True)))
        self.assertEqual(a.shape, (288, 32))
        self.assertTrue(np.all(b[:, :8] >= 768))
        np.testing.assert_array_equal(a[:, 8:], b[:, 8:])
        reduced = np.concatenate(list(schedule(7, 2, omit=0)))
        np.testing.assert_array_equal(reduced, a[a != 0])

    def test_inference_inputs_and_translation(self):
        x = [[15, 13, 9, 1, 6, 10, 8]]
        shift = [[44, 42, 38, 1, 6, 39, 37]]
        for arm in ('centered', 'center_only'):
            np.testing.assert_allclose(inputs(x, arm, [[2, 3]]), inputs(shift, arm), atol=1e-14)
        np.testing.assert_array_equal(inputs(x, 'internal', [[2, 3]]), inputs(x, 'raw'))
        self.assertFalse(np.array_equal(inputs(x, 'external', [[2, 3]]), inputs(x, 'raw')))

    def test_common_cue_and_exam_blindness(self):
        events = stream(13)
        for i in range(0, 20, 5):
            self.assertEqual(len({e[2] for e in events[i:i+5] if e[1] != 'stable'}), 1)
        event = events[0]
        def run(e):
            v = Value()
            result = lesson(Archive(Base(), None), v, 'value', e)
            return result, v.state()
        self.assertEqual(run(event), run((*event[:-1], None)))


if __name__ == '__main__':
    unittest.main()
