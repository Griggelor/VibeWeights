"""Cross-platform integrity and order-effect regression."""
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from review_scope03 import HOME,read,pins,review


class TestScopeEvidence(unittest.TestCase):
    def test_hash_paths_are_portable(self):
        actual=pins(HOME)
        self.assertEqual(len(actual),10)
        self.assertIn("pt03-chest/report.json",actual)
        self.assertEqual(actual,read(HOME/"checksums.json"))

    def test_reconstruct_scoped_result(self):
        with redirect_stdout(StringIO()):
            result=review()
        self.assertEqual(result,read(HOME/"comparison.json"))
        self.assertEqual(result["status"],"PASS_SCOPED")
        for family in result["families"].values():
            self.assertEqual(family["changed"],4)
            self.assertFalse(any(c["losses"] for c in family["comparison"].values()))
