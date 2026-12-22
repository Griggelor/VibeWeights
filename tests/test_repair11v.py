"""Access to a new source depends on prior validation loss only."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from trial_repair11v import study


@unittest.skipIf(np is None, 'optional NumPy')
class TestRepair(unittest.TestCase):
    def test_exact_model_does_not_consult_supplier(self):
        def data(seed):
            x = np.random.default_rng(seed).normal(size=(30, 8))
            return x, np.ones(30, dtype=bool), x[:, [0, 3, 5]]
        supplier = Mock(side_effect=RuntimeError('unexpected payment'))
        original, (selected, patch), _, _ = study(data(1), data(2), supplier)
        supplier.assert_not_called()
        self.assertIsNone(patch)
        self.assertEqual(original, selected)
