"""An older unseen list can change too. Keep each original comparison intact."""
from pathlib import Path
import string
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from protect11cx import _collisions, cw


class Collision(unittest.TestCase):
    def test_multiple_lists_do_not_mask_primary_regression(self):
        alphabet = list(' '+string.ascii_letters)
        cols = np.ones((len(alphabet), 1), dtype='<f4')
        base = cw.LexicalHeads(['temperature'], alphabet, cols)
        cols[alphabet.index('i')] = -20
        old = cw.LexicalHeads(['temperature'], alphabet, cols)
        prior = ('temperature', 'arctic')
        latest = ('temperature', 'nippy')
        control = ('temperature', 'frigid')
        answer = {('temperature', 'blazing'): -1}
        changed = _collisions(base, old, [prior, latest], {latest}, answer)
        self.assertEqual([x['group'] for x in changed], ['CV', 'CW'])
        self.assertEqual(changed[0]['shared_rows'], {'blazing': [alphabet.index('i')]})
        for retained in ([prior], [control, latest], [latest, prior, control]):
            with self.assertRaises(ArithmeticError):
                _collisions(base, old, retained, {latest}, answer)
