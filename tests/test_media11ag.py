"""Exercise file/teacher separation and replay with a cheap replacement encoder."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

MEDIA = all(importlib.util.find_spec(m) is not None for m in ['numpy', 'PIL'])
if MEDIA:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    import numpy as np
    from PIL import Image
    from media11ag import observe, EvidenceLedger, vector
    from vibeweights.evidence11ag import LedgerError


@unittest.skipUnless(MEDIA, 'optional NumPy and Pillow')
class LocalFiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_file_replay_withdrawal_and_tamper(self):
        def encode(images):
            return np.array([np.asarray(i).mean(axis=(0, 1)) for i in images])
        def record(i, color, teach):
            path = self.root/f'{i}.png'
            Image.new('RGB', (40, 30), color).save(path)
            item = dict(file=path, family=str(i), source=path.name, scene=str(i), rights='self',
                        label=color if teach else None, cue='Farbe')
            return observe(self.root, item, encode, 'mean', teach)
        first = record(0, 'red', True)
        second = record(1, 'blue', True)
        self.assertEqual(record(2, 'crimson', False)['label'], 'red')
        with self.assertRaises(LedgerError):
            record(3, 'red', False)
        ledger = EvidenceLedger(self.root/'journal.jsonl')
        ledger.revoke(first['observation'], 'withdraw red')
        self.assertIsNone(record(4, 'navy', False)['label'])
        (self.root/(second['observation']+'.npy')).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed feature'):
            record(5, 'azure', False)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'optional FFmpeg')
    def test_bounded_movie_direction(self):
        vectors = []
        for reverse in [False, True]:
            path = self.root/f'{int(reverse)}.mp4'
            x = np.zeros((16, 48, 64, 3), dtype=np.uint8)
            for i, frame in enumerate(x):
                frame[:, :, 0] = 15*i
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', '64x48', '-r', '8', '-i', 'pipe:0', '-c:v', 'mpeg4',
                            '-threads', '1', str(path)], input=(x[::-1] if reverse else x).tobytes(), check=True)
            z, info = vector(path, lambda ims: [[np.asarray(im).mean()] for im in ims], [500, 1500])
            self.assertEqual(info['frames'], 8)
            vectors.append(z)
        self.assertGreater(vectors[0][-1], 0)
        self.assertLess(vectors[1][-1], 0)
