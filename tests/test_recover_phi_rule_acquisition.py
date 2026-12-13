import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import recover_phi_rule_acquisition as a
class RecoveryFixture(unittest.TestCase):
    def test_exact_source(self):
        p=a.source_check();self.assertEqual({k:len(v) for k,v in p.items()},{'practice':24,'validation':20,'held':28})
    def test_all_arms_and_schedule(self):
        self.assertEqual(len(a.ARMS),4)
        schedules=[a.schedule(k) for k in a.ARMS]
        self.assertEqual(len(schedules[0]),48)
        self.assertTrue(all([(v['row'],v['epoch']) for v in x]==[(v['row'],v['epoch']) for v in schedules[0]] for x in schedules))
        self.assertEqual(len({tuple(v['wanted'] for v in x) for x in schedules}),4)
        for x in schedules:
            self.assertEqual(len({v['row'] for v in x[:24]}),24)
            self.assertEqual(len({v['row'] for v in x[24:]}),24)
        with self.assertRaises(RuntimeError):a.schedule('bad')
    def test_partitions(self):
        self.assertEqual(len(a.parts('validation')),10);self.assertEqual(len(a.parts('held')),14)
        for split in ('validation','held'):
            self.assertEqual([r for p in a.parts(split) for r in p],a.original.cohort(split))
    def test_fail_closed_missing_arm_and_rows(self):
        with self.assertRaises(RuntimeError):a.check_chain({'steps':[]},[],'a','0','1')
        with self.assertRaises(RuntimeError):a.validate_rows([],a.original.cohort('validation'),False)
if __name__=='__main__':unittest.main()
