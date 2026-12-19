from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pt01_evaluation import comparison


class TestGate(unittest.TestCase):
    def test_strict_controls(self):
        def row(flags, controls=5):
            return dict(applications=sum(flags), controls=controls,
                        correct=list(flags)+[True]*controls+[False]*(5-controls))
        parent = row([1,0,0,0])
        self.assertTrue(comparison(parent, row([1,1,1,0]))["passed"])
        self.assertFalse(comparison(parent, row([0,1,1,1]))["passed"])
        self.assertFalse(comparison(parent, row([1,1,1,1],4))["passed"])
        self.assertFalse(comparison(row([0,0,0,0],4), row([1,1,1,1]))["passed"])
