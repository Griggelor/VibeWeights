import unittest
import hashlib
from io import open as io_open
from contextlib import ExitStack
import sys
from pathlib import Path
from unittest import mock
import tempfile

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import episodes11ap as m


class Archive:
    def __init__(self, path):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self, path):
        return path.encode()


def fake_load(file, **kwargs):
    path = file.read().decode()
    a, p, s = (int(path.split('/')[1][1:]), int(path.split('/')[2][1:]),
               int(path.split('/')[3][1:3]))
    return np.broadcast_to(a * 100000 + p * 10000 + s * 100 + np.arange(45), (125, 45))


def fake_vector(rows):
    out = np.zeros((len(rows), 512))
    out[:, 0] = [row[0, 0] for row in rows]
    return out


class EpisodeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        archive = Path(self.temp.name) / 'activities.zip'
        archive.write_bytes(b'archive')
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch('builtins.open', side_effect=lambda *a, **k: io_open(archive, *a[1:], **k)))
        self.stack.enter_context(mock.patch.object(m, 'HASH', hashlib.sha256(b'archive').hexdigest()))
        self.stack.enter_context(mock.patch.object(m.zipfile, 'ZipFile', Archive))
        self.stack.enter_context(mock.patch.object(m.np, 'loadtxt', fake_load))
        self.stack.enter_context(mock.patch.object(m, 'vector', fake_vector))


    def test_splits_order_alignment_and_separation(self):
        all_events = set()
        for name, count, people, pair_count in [('explore', 720, range(1, 5), 30),
                                                ('witness', 144, (5, 6), 12),
                                                ('sealed', 360, (7, 8), 30)]:
            x, manifest = m.episodes(name)
            assert x.shape == (count, 2, 5, 512)
            assert x.dtype.kind == 'f'
            assert len(manifest) == count
            assert {r[0] for r in manifest} == set(m.ACTIVITIES)
            assert {r[1] for r in manifest} == set(people)
            assert {r[2] for r in manifest} == set(range(1, 2 * pair_count, 2))
            for i, (a, p, s) in enumerate(manifest):
                for d in (0, 1):
                    event = (a, p, s + d)
                    assert event not in all_events
                    all_events.add(event)
                    assert np.array_equal(x[i, d, :, 0], a * 100000 + p * 10000 + (s + d) * 100 + np.array(m.COLUMNS))
            if name != 'explore':
                assert manifest == sorted(manifest)
            else:
                assert manifest == m.episodes(name)[1]
                for b in range(6):
                    block = manifest[b * 120:(b + 1) * 120]
                    assert all(sum(a == aa and p == pp for a, p, _ in block) == 5
                               for aa in m.ACTIVITIES for pp in people)
                    assert {r[2] for r in block} == set(range(1 + 10*b, 11 + 10*b, 2))


    def test_invalid_split_digest_and_sensor(self):
        with self.assertRaisesRegex(ValueError, 'invalid split'):
            m.episodes('other')
        m.HASH = 'wrong'
        with self.assertRaisesRegex(ValueError, 'archive drift'):
            m.episodes('witness')
        m.HASH = hashlib.sha256(b'archive').hexdigest()
        m.np.loadtxt = lambda *args, **kwargs: np.full((125, 45), np.nan)
        with self.assertRaisesRegex(ValueError, 'bad sensor'):
            m.episodes('witness')
