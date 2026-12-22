"""Structural tests for the pixel-only PT11AH region proposal API."""
import unittest

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
    import PIL
except ImportError:
    np = None
else:
    from PIL import Image
    from vibeweights.region11ah import components, iou, propose
    from region11ah import new_sets


@unittest.skipIf(np is None, 'optional numeric and media dependencies')
class Region11AHTests(unittest.TestCase):
    def test_components_and_inclusive_iou(self):
        parts = components(np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], bool))
        self.assertEqual(len(parts), 1)
        self.assertEqual(iou((0, 0, 9, 9), (0, 0, 9, 9)), 1.0)
        self.assertAlmostEqual(iou((0, 0, 9, 9), (5, 0, 14, 9)), 1 / 3)

    def test_foreground_free_image_abstains(self):
        model = {'label': 'known', 'template': np.zeros((32, 32, 3)).tolist()}
        self.assertEqual(propose(Image.new('RGB', (40, 40), 'white'), model), [])

    def test_development_and_heldout_groups_are_separate(self):
        dev, heldout = new_sets()
        self.assertEqual(len(dev), 24)
        self.assertEqual(len(heldout), 256)
        self.assertEqual(sum(kind == 'known' for kind, _ in heldout), 192)
        self.assertEqual(sum(kind == 'foreign' for kind, _ in heldout), 64)


if __name__ == '__main__':
    unittest.main()
