"""Regression and isolation checks for the N64 controls."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from vibeweights import dream_read
if __package__:
    from . import controls64 as c
else:
    import controls64 as c


class Controls(unittest.TestCase):
    def test_local_identity(self):
        # Independent predictions from reflection63.memory(), including mistakes.
        expected = [
            0x0000000033330000, 0xFAF0FAF0FAF0FAF0,
            0x0F330F33F033F033, 0x0066660000666600,
            0xAAAAAFEF02000F0F, 0xC3C3C300C3C3C300,
            0xF8FCA88080FF0000, 0x0F4F088E040D088E,
        ]
        rows = json.loads((c._N62 / 'result.json').read_bytes())['result']['local']['rows']
        paths = sys.path.copy()
        actual = c.memories()
        self.assertEqual(sys.path, paths)
        self.assertEqual(list(actual), [row['id'] for row in rows])
        self.assertEqual(list(actual.values()), expected)

    def test_changed_digest(self):
        with patch.object(c.growth12, 'digest', return_value='0' * 64):
            with self.assertRaisesRegex(ValueError, 'history mismatch'):
                c.memories()

    def test_budget(self):
        pool = [f'{i:06b}' for i in range(32)]
        seen = []

        def answer(x):
            self.assertIn(x, pool)
            self.assertNotIn(x, seen)
            seen.append(x)
            return int(x[-1])

        asked, mask = c.baseline(pool, answer)
        self.assertEqual(len(seen), 24)
        self.assertEqual(asked, seen)
        self.assertEqual(mask, 0xAAAAAAAAAAAAAAAA)

    def test_no_billing_on_bad_input(self):
        pool = [f'{i:06b}' for i in range(32)]
        for invalid in [pool[:-1], pool + ['111111'], pool[:-1] + pool[:1]]:
            with self.assertRaises(ValueError):
                c.baseline(invalid, self.fail)

    def test_all_positions_after_restart(self):
        masks = [0, (1 << 64) - 1, *(1 << i for i in range(64)), 0]
        run = subprocess.run

        def inspect(argv, **kwargs):
            self.assertIn('-I', argv)
            self.assertIn('-S', argv)
            folder = Path(kwargs['cwd'])
            self.assertEqual(list(folder.iterdir()), [folder / 'dream_read.py'])
            self.assertEqual((folder / 'dream_read.py').read_bytes(), Path(dream_read.__file__).read_bytes())
            self.assertEqual(list(map(int, kwargs['input'].splitlines())), masks)
            return run(argv, **kwargs)

        with patch.object(dream_read, 'predict', side_effect=AssertionError), \
             patch.object(subprocess, 'run', side_effect=inspect) as call:
            rows = c.cold(masks)
            call.assert_called_once()
        self.assertEqual(rows, [list(map(int, f'{m:064b}'[::-1])) for m in masks])
        self.assertTrue(all(type(bit) is int for row in rows for bit in row))
        self.assertIsNot(rows[0], rows[-1])

    def test_invalid_masks(self):
        for bad in (True, -1, 1 << 64, 1.0, '0'):
            with self.assertRaises(ValueError):
                c.cold([0, bad])
