"""Small deterministic tests for the isolated visual projection."""
import sys
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.vision11af import Projector, clip_features, pooled_rgb
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from vision11af import run, scenes, temporal_scenes


@unittest.skipIf(np is None, 'optional NumPy')
class VisionTests(unittest.TestCase):
    def test_synthetic_paired_controls(self):
        results = run()
        for task in ('appearance', 'arrow', 'video'):
            self.assertEqual(results[task], dict(correct=80, total=80, paired_opposite=40))
        for task in ('appearance_color_removed', 'arrow_heads_removed', 'video_mean_only'):
            self.assertEqual(results[task], dict(correct=40, total=80, paired_opposite=0))
        self.assertEqual(results['interior_phases'], dict(correct=80, total=80, paired_opposite=40))
        self.assertEqual(results['interior_endpoints_only'], dict(correct=40, total=80, paired_opposite=0))
        self.assertEqual(results['chain']['correct'], 160)
        self.assertEqual(results['chain']['continuous_correct'], 80)
        self.assertEqual(results['chain_default_grid']['correct'], 79)
        self.assertEqual(results['chain_heads_removed']['correct'], 40)


    def test_reverse_changes_only_temporal_part(self):
        clips, _ = scenes('video', 1, 25)
        a, b = [clip_features(c) for c in clips]
        mid = len(a) // 2
        np.testing.assert_allclose(a[:mid], b[:mid], atol=1e-14)
        np.testing.assert_allclose(a[mid:], -b[mid:])
        self.assertGreater(np.linalg.norm(a[mid:]), 0)

    def test_matching_frames_and_endpoints_have_different_phase_features(self):
        clips, _ = temporal_scenes(1, 21)
        a, b = clips
        np.testing.assert_array_equal(a[0], b[0])
        np.testing.assert_array_equal(a[-1], b[-1])
        np.testing.assert_array_equal(a, b[::-1])
        np.testing.assert_allclose(clip_features(a), clip_features(b), atol=1e-14)
        self.assertGreater(np.linalg.norm(clip_features(a, phases=True) -
                                          clip_features(b, phases=True)), 0)

    def test_encoder_and_fit_are_real(self):
        clips, labels = scenes('appearance', 12, 3)
        # A replaceable frame encoder that retains just the RGB mean.
        encoder = lambda x: np.asarray(x).mean(axis=(1, 2))
        model = Projector(encoder=encoder, ridge=.01)
        with self.assertRaises(ValueError):
            model.transform(clips)
        model.fit(clips, np.eye(2)[labels])
        self.assertEqual(model.transform(clips).shape, (24, 2))
        self.assertGreater((model.transform(clips).argmax(1) == labels).sum(), 20)
        self.assertTrue(np.any(model.weights != 0))

    def test_rejects_bad_inputs(self):
        for bad in (np.zeros((8, 8, 3)), np.zeros((0, 8, 8, 3)),
                    np.full((1, 8, 8, 3), np.nan), np.full((1, 8, 8, 3), 2)):
            with self.assertRaises(ValueError):
                pooled_rgb(bad)
        with self.assertRaises(ValueError):
            Projector(ridge=0)
        with self.assertRaises(ValueError):
            Projector().fit([np.zeros((1, 8, 8, 3))], [[float('nan')]])


if __name__ == '__main__':
    unittest.main()
