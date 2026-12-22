"""Small, read-only paired retention panels."""
import copy
import json
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from retention11ae import audit
    from teaching11ad import names, phrase
    from vibeweights.lesson11ab import tokens


class Teacher:
    def __init__(self):
        self.names = names(1)
        self.keys = []

    def draw(self, task, n, key):
        self.keys.append((task, key))
        x = np.zeros((n, 10))
        x[:, 0] = np.arange(n) % 2
        old = np.column_stack((x[:, 0], 1-x[:, 0]))
        return x, old, (x[:, 0] if task != 43 else 1-x[:, 0]).astype(int)


def patch(source, complement=False):
    return dict(kind='patch', source=source, column=0, low=None, high=None,
                complement=complement)


@unittest.skipIf(np is None, 'optional NumPy')
class RetentionTests(unittest.TestCase):
    def test_paired_language_routes_and_immutability(self):
        teacher = Teacher()
        before = dict(reader={}, paths=[patch(0), patch(0), patch(0), patch(2)], last=1)
        after = copy.deepcopy(before)
        after['paths'][0]['complement'] = True
        word = tokens(phrase(teacher.names[0], 2))[2]
        after['reader'][word] = [2, -2]
        origins = [0, 1, 1, 1]
        original = copy.deepcopy((before, after, origins))
        result = audit(teacher, before, after, origins)
        self.assertEqual((before, after, origins), original)
        self.assertEqual(result['rare']['ids'], [0, 1, 2])
        self.assertEqual(result['rare']['uses'], [0, 0, 0])
        self.assertEqual(result['rare']['changed'], 1)
        self.assertEqual(result['rare']['gain'], 32)
        self.assertEqual(result['dependent']['routes'], 1)
        self.assertEqual(result['dependent']['changed'], 1)
        self.assertEqual(result['known']['loss'], 32)
        self.assertEqual(result['random']['n'], 32)
        self.assertIn((43, 'retention11ae/random-control'), teacher.keys)
        self.assertLess(len(json.dumps(result, separators=(',', ':'))), 1024)
        self.assertEqual(audit(teacher, before, after, origins), result)

    def test_usage_orders_roots_and_excludes_frequently_selected(self):
        teacher = Teacher()
        word = tokens(phrase(teacher.names[0], 2))[2]
        state = dict(reader={word: [0, 0, -2]},
                     paths=[patch(0), patch(0), patch(0), patch(0)], last=0)
        result = audit(teacher, state, state, [0, 0, 0, 0])
        self.assertEqual(result['rare']['ids'], [1, 2, 3])
        self.assertEqual(result['rare']['uses'], [0, 0, 0])
        self.assertEqual(result['rare']['changed'], 0)

    def test_missing_route_and_empty_lineage(self):
        teacher = Teacher()
        before = dict(reader={}, paths=[patch(0)], last=0)
        after = dict(reader={}, paths=[], last=1)
        result = audit(teacher, before, after, [43])
        self.assertEqual(result['rare']['missing'], 1)
        self.assertEqual(result['rare']['n'], 0)
        self.assertEqual(audit(teacher, after, after, [])['rare']['routes'], 0)


if __name__ == '__main__':
    unittest.main()
