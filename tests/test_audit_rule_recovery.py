import sys,unittest,struct,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_rule_recovery as a
class AuditFixture(unittest.TestCase):
    def test_schedule(self):
        schedules=[a.schedule(k) for k in a.ARMS]
        self.assertTrue(all(len(x)==48 for x in schedules))
        self.assertEqual(len({tuple(v['wanted'] for v in x) for x in schedules}),4)
        self.assertEqual(len({v['row'] for v in schedules[0]}),24)
    def test_invalid_checkpoint(self):
        with self.assertRaises(RuntimeError):a.array_state(b'')
        with self.assertRaises(RuntimeError):a.array_state(struct.pack('<Q',2)+b'{}'+b'0')
        with self.assertRaises(RuntimeError):a.unique_object([('x',1),('x',2)])
    def test_fixed_cohort(self):
        self.assertEqual([len(a.cohort(s)) for s in ('practice','validation','held')],[24,20,28])
        self.assertFalse(a.correct(dict(terminated=True,text='cedar or maple'),'cedar'))
    def test_incomplete_all_arm_mode(self):
        with self.assertRaises(RuntimeError):a.audit(Path('.'),dict(run=a.RUN,head=a.HEAD,scope='all-arms',arms=['b'],artifacts=[]))
if __name__=='__main__':unittest.main()
