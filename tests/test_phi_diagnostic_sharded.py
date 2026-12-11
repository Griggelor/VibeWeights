import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import recover_phi_diagnostic_sharded as p
class ShardedDiagnosticTest(unittest.TestCase):
    def test_exact_partition(self):
        rows={k:[] for k in p.original.cohort()}
        for k,v in p.partition().items():
            self.assertEqual(len(next(iter(v.values()))),8)
            for s,r in v.items():rows[s].extend(r)
        self.assertEqual(rows,p.original.cohort())
        self.assertEqual(len(p.SHARDS),5)
if __name__=='__main__':unittest.main()
