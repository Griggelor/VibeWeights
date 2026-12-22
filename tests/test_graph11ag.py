"""Development checks for the controlled raster reader."""
import sys
import unittest
from pathlib import Path
try:
    import numpy
    import PIL
except ImportError:
    numpy = PIL = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from graphs11ag import scene
    from vibeweights.graph11ag import follow, read_graph


@unittest.skipIf(numpy is None or PIL is None, 'optional NumPy and Pillow')
class GraphReaderTests(unittest.TestCase):
    def test_reads_both_branches_and_scaled_glyphs(self):
        for scale in (1, 2, 3):
            image, _ = scene(1, 'GIKMOQ', scale=scale, shift=(7, 11))
            self.assertEqual(follow(image, 'G', {'I': '0'})['path'], ['G', 'I', 'K', 'O', 'Q'])
            self.assertEqual(follow(image, 'G', {'I': '1'})['path'], ['G', 'I', 'M', 'O', 'Q'])
            self.assertEqual(len(read_graph(image)['edges']), 6)

    def test_missing_and_contradictory_evidence_abstains(self):
        for fault in ('arrow', 'hint', 'conflict'):
            image, _ = scene(1, 'GIKMOQ', scale=2, fault=fault)
            self.assertEqual(follow(image, 'G', {'I': '0'})['status'], 'abstain')
        image, _ = scene(1, 'GIKMOQ')
        self.assertEqual(follow(image, 'G', {})['status'], 'abstain')
        self.assertEqual(follow(image, 'Z', {'I': '0'})['status'], 'abstain')

    def test_legacy_reproduces_ocr_failure(self):
        image, _ = scene(1, 'GIKMOQ', scale=1)
        self.assertEqual(follow(image, 'G', {'I': '0'}, legacy=True)['status'], 'abstain')
        self.assertEqual(follow(image, 'G', {'I': '0'})['status'], 'ok')


if __name__ == '__main__':
    unittest.main()
