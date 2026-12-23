import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zipfile
import sys

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import film11aq as film


class FilmTest(unittest.TestCase):
    def test_motion_and_causality(self):
        frames = np.zeros((21, 48, 64), dtype=np.uint8)
        frames[1:16:2, :12, :8] = 255
        frames[16:, 12:24, 8:16] = np.arange(5)[:, None, None] * 30
        x = film.features(frames[:16])
        last = film.motion(frames[11:16])
        target = film.motion(frames[16:])
        self.assertEqual(x.shape, (512,))
        self.assertEqual(target.shape, (32,))
        self.assertGreater(last[0], 0)
        self.assertGreater(target[9], 0)
        self.assertFalse(np.array_equal(last, target))
        self.assertTrue(np.all((target >= 0) & (target <= 1)))
        changed = frames.copy()
        changed[16:] = 255
        np.testing.assert_array_equal(x, film.features(changed[:16]))
        np.testing.assert_array_equal(last, film.motion(changed[11:16]))
        self.assertFalse(np.array_equal(target, film.motion(changed[16:])))
        changed = frames.copy()
        changed[15] = 255
        self.assertFalse(np.array_equal(x, film.features(changed[:16])))

    def test_archive_splits_and_determinism(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'views.zip'
            with zipfile.ZipFile(path, 'w') as z:
                for person in 'ABCDEFG':
                    for action in range(11):
                        for camera in (1, 5):
                            z.writestr(f'EXP_{person}1_{action}_act_cam{camera}_frames_0_41.avi', b'video')
            frames = np.broadcast_to(np.arange(42, dtype=np.uint8)[:, None, None], (42, 48, 64)).copy()
            with patch.object(film, 'sha', return_value=film.SOURCE), patch.object(film, 'decode', return_value=frames):
                result = film.load(path)
                again = film.load(path)
            events = []
            for split, expected in [('train', set(range(4))), ('dev', {4}), ('test', {5, 6})]:
                x, y, last, manifest = result[split]
                self.assertEqual(x.shape, (len(manifest), 512))
                self.assertEqual(y.shape, (len(manifest), 32))
                self.assertEqual(last.shape, y.shape)
                self.assertEqual({row[0] for row in manifest}, expected)
                self.assertEqual({row[3] for row in manifest}, {16, 37})
                self.assertEqual(manifest, again[split][3])
                np.testing.assert_array_equal(x, again[split][0])
                events.append({row[2] for row in manifest})
            self.assertFalse(events[0] & events[1] or events[0] & events[2] or events[1] & events[2])
            self.assertNotIn(5, {row[1] for split in ('train', 'dev') for row in result[split][3]})
            self.assertIn(5, {row[1] for row in result['test'][3]})
            with patch.object(film, 'sha', return_value='wrong'):
                with self.assertRaises(ValueError):
                    film.load(path)


if __name__ == '__main__':
    unittest.main()
