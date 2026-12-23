import sys
from pathlib import Path
from unittest import mock

import unittest
try:
    import numpy as np
except ImportError:
    np = None


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
if np is not None:
    import material11an as m


@unittest.skipIf(np is None, 'optional NumPy')
class MaterialTests(unittest.TestCase):
    def test_stage_definitions_and_balanced_shuffle(self):
        assert not (set(m.ACTIVITIES[1]) & (set(m.TARGET) | set(m.SOURCE)))
        assert len(set(m.IMAGE_CLASSES[1]) - set(m.IMAGE_CLASSES[0])) == 4
        assert set(m.SEGMENTS[0][0]).isdisjoint(m.SEGMENTS[0][1])
        x = np.arange(384 * 2).reshape(384, 2)
        y = np.repeat(np.arange(6), 64)
        a, labels = m._shuffle_train((x, y), 0, 0)
        assert np.array_equal(a, m._shuffle_train((x, y), 0, 0)[0])
        assert np.array_equal(np.bincount(labels[:96]), [16] * 6)
        assert np.array_equal(np.bincount(labels), [64] * 6)
        assert not np.array_equal(labels, y)


    def test_motion_subject_and_window_splits(self):
        class Archive:
            def read(self, path):
                return b''
        log = []
        with mock.patch.object(m.np, 'loadtxt', return_value=np.zeros((125, 6))), \
             mock.patch.object(m, 'vector', side_effect=lambda rows: np.zeros((len(rows), 512))):
            parts = m._motion(Archive(), 0, 0, log)
        assert [len(y) for _, y in parts] == [384, 48, 96, 192]
        for (_, y), n in zip(parts, m.COUNTS):
            assert np.array_equal(np.bincount(y), [n] * 6)
        paths = [r[-1] for r in log]
        assert len(paths) == len(set(paths))
        for part, group in enumerate(m.PEOPLE):
            assert {int(r[-1].split('/p')[1].split('/')[0]) for r in log if r[2] == part} == set(group)


    def test_reject_invalid_stage(self):
        with self.assertRaises((AssertionError, ValueError)):
            m.material(2)
