import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import recover_phi_scope_binding as a
class RecoveryFixture(unittest.TestCase):
    def test_exact_source(self):a.source_check()
    def test_partitions(self):
        for split,n in [('validation',5),('held',8)]:
            p=a.partitions(split);self.assertEqual(len(p),n);self.assertTrue(all(1<=len(x)<=2 for x in p))
            self.assertEqual([x for rr in p for x in rr],a.original.cohort(split))
    def test_missing_arm_fails(self):
        rows=[dict(x,formats={}) for x in a.partitions('held')[0]]
        with self.assertRaises(RuntimeError):a.validate_rows('held',0,rows)
if __name__=='__main__':unittest.main()
