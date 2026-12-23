import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import film11as as film
from film11aq import features, motion


def moving(direction):
    frames = np.zeros((5, 48, 64), dtype=np.uint8)
    for i in range(5):
        x = 10 + 3 * (i if direction > 0 else 4-i)
        frames[i, 10:30, x:x+20] = 255
    return frames


class DenseFilmTest(unittest.TestCase):
    def test_events(self):
        still = np.zeros((5, 48, 64), dtype=np.uint8)
        right, left = moving(1), moving(-1)
        self.assertEqual(film.event_label(still, right), 1)
        self.assertEqual(film.event_label(right, still), 2)
        self.assertEqual(film.event_label(right, left), 3)
        self.assertEqual(film.event_label(left, right), 3)
        self.assertEqual(film.event_label(right, right), 0)
        self.assertGreater(film.block_summary(right)[1], .5)
        self.assertLess(film.block_summary(left)[1], -.5)

    def test_spacing(self):
        self.assertEqual(list(film.starts(36)), [])
        self.assertEqual(list(film.starts(371)), list(range(0, 370, 37)))

    def test_load_causality_and_splits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'kth.json').write_text(json.dumps({n + '.zip': 'ok' for n in film.CLASSES}))
            for name in film.CLASSES:
                with zipfile.ZipFile(root / (name + '.zip'), 'w') as archive:
                    for person in (11, 19, 22):
                        filename = f'person{person:02d}_{name}_d1_uncomp.avi'
                        archive.writestr(filename, filename.encode())
            frames = np.zeros((371, 48, 64), dtype=np.uint8)
            frames[27:32], frames[32:37] = moving(1), moving(-1)
            modified = frames.copy()
            modified[32:37] = 0
            with patch.object(film, 'DATA', root), patch.object(film, 'sha', return_value='ok'), patch.object(film, 'decode', return_value=frames) as decode:
                result = film.load(root)
                self.assertEqual(decode.call_count, 18)
            with patch.object(film, 'DATA', root), patch.object(film, 'sha', return_value='ok'), patch.object(film, 'decode', return_value=modified):
                changed = film.load(root)
            hashes = []
            for split, person in (('train', 11), ('dev', 19), ('test', 22)):
                x, y, last, manifest, desc, events = result[split]
                self.assertEqual(x.shape, (60, 512))
                self.assertEqual(y.shape, (60, 32))
                self.assertEqual(desc.shape, (60, 11))
                self.assertEqual(events.shape, (60,))
                self.assertEqual({row[0] for row in manifest}, {person})
                self.assertEqual([row[3] for row in manifest[:10]], list(range(32, 370, 37)))
                self.assertEqual(events[0], 3)
                self.assertEqual(changed[split][5][0], 2)
                np.testing.assert_array_equal(x[0], changed[split][0][0])
                np.testing.assert_array_equal(last[0], changed[split][2][0])
                np.testing.assert_array_equal(desc[0], changed[split][4][0])
                np.testing.assert_array_equal(x[0], features(frames[16:32]))
                np.testing.assert_array_equal(y[0], motion(frames[32:37]))
                self.assertAlmostEqual(desc[0, 0], last[0].mean(), places=6)
                hashes.append({row[2] for row in manifest})
            self.assertFalse(hashes[0] & hashes[1] or hashes[0] & hashes[2] or hashes[1] & hashes[2])
            with patch.object(film, 'DATA', root), patch.object(film, 'sha', return_value='bad'):
                with self.assertRaises(ValueError):
                    film.load(root)


if __name__ == '__main__':
    unittest.main()
