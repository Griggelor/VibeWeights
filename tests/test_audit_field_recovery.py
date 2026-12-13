import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_field_recovery as a
class AuditFixture(unittest.TestCase):
    def test_cohort(self):
        self.assertEqual(len(a.cohort('validation')),10);self.assertEqual(len(a.cohort('held')),15)
        self.assertEqual(len({r['id'] for s in ('validation','held') for r in a.cohort(s)}),25)
    def test_modes(self):
        r=a.cohort('validation')[0]
        self.assertEqual(a.expected(r,'wrong-field-a','value')[1],'unknown')
        self.assertEqual(a.expected(r,'wrong-field-a','scope_check')[1],'unknown')
        self.assertEqual(a.expected(r,'wrong-field-a','field_read')[1],'shape')
        self.assertTrue(a.bounded('Answer: shape.','shape'))
        self.assertFalse(a.bounded('shape or unknown','shape'))
    def test_complete_rejects_partial(self):
        with self.assertRaises(RuntimeError):a.audit(Path('.'),dict(run=a.RUN,head=a.HEAD,scope='complete',held_shards=[1,2,4],artifacts=[]))
if __name__=='__main__':unittest.main()
