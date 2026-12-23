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
import film11ar as film
from film11aq import features, motion


class FilmTransferTest(unittest.TestCase):
    def test_spacing(self):
        self.assertEqual(film.starts(36), [])
        for n in (37, 73, 74, 296, 500, 1000):
            starts = film.starts(n)
            self.assertEqual(len(starts), min(8, n // 37))
            self.assertTrue(all(b - a >= 37 for a, b in zip(starts, starts[1:])))
            self.assertLessEqual(starts[-1] + 37, n)

    def test_load_and_causality(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            checksums = {name + '.zip': 'ok' for name in film.CLASSES}
            (root / 'kth.json').write_text(json.dumps(checksums))
            for name in film.CLASSES:
                with zipfile.ZipFile(root / (name + '.zip'), 'w') as archive:
                    for person in (11, 19, 22):
                        filename = f'person{person:02d}_{name}_d1_uncomp.avi'
                        archive.writestr(filename, filename.encode())
            frames = np.broadcast_to(np.arange(100, dtype=np.uint8)[:, None, None], (100, 48, 64)).copy()
            with patch.object(film, 'DATA', root), patch.object(film, 'sha', return_value='ok'), patch.object(film, 'decode', return_value=frames):
                result = film.load(root)
                again = film.load(root)
            events = []
            for split, person in (('train', 11), ('dev', 19), ('test', 22)):
                x, y, last, manifest, desc = result[split]
                self.assertEqual(x.shape, (12, 512))
                self.assertEqual(y.shape, (12, 32))
                self.assertEqual(last.shape, y.shape)
                self.assertEqual(desc.shape, (12, 8))
                self.assertEqual({row[0] for row in manifest}, {person})
                self.assertEqual(manifest, again[split][3])
                events.append({row[2] for row in manifest})
                cut = manifest[0][3]
                np.testing.assert_array_equal(x[0], features(frames[cut-16:cut]))
                np.testing.assert_array_equal(y[0], motion(frames[cut:cut+5]))
                np.testing.assert_array_equal(last[0], motion(frames[cut-5:cut]))
                self.assertAlmostEqual(desc[0, 0], last[0].mean(), places=6)
                altered = frames.copy()
                altered[cut:] = 255
                np.testing.assert_array_equal(desc[0], film.descriptors(altered[cut-32:cut]))
            self.assertFalse(events[0] & events[1] or events[0] & events[2] or events[1] & events[2])
            with patch.object(film, 'DATA', root), patch.object(film, 'sha', return_value='bad'):
                with self.assertRaises(ValueError):
                    film.load(root)


if __name__ == '__main__':
    unittest.main()
