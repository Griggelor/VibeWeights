import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
class FrozenColdTest(unittest.TestCase):
    def test_exact_core_and_missing_material(self):
        import probe_granite_paired_relevance_cold_only as p
        p.check_core()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):p.verify(Path(d))
