import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_scope_recovery as a
class ScopeAuditFixture(unittest.TestCase):
    def test_fixed_cohort(self):
        self.assertEqual(len(a.cohort('validation')),10);self.assertEqual(len(a.cohort('held')),15)
        self.assertEqual(len({r['id'] for s in ('validation','held') for r in a.cohort(s)}),25)
    def test_counterfactual(self):
        r=a.cohort('validation')[0]
        self.assertEqual(a.expected(r,'match-a','keyed')[1],'copper')
        self.assertEqual(a.expected(r,'match-b','sparse')[1],'wool')
        self.assertEqual(a.expected(r,'wrong-field-a','keyed')[1],'unknown')
        self.assertEqual(a.expected(r,'wrong-entity-b','sparse')[1],'unknown')
    def test_whole_answer(self):
        r=a.cohort('validation')[0]
        self.assertTrue(a.bounded('Nervaku\'s material is copper.',r,'copper'))
        self.assertFalse(a.bounded('Nervaku material is copper.',r,'copper'))
        self.assertFalse(a.bounded('copper or unknown',r,'copper'))
        self.assertTrue(a.bounded('There is no recorded material entry for Nervaku.',r,'unknown'))
    def test_complete_rejects_partial(self):
        with self.assertRaises(RuntimeError):a.audit(Path('.'),dict(run=a.RUN,head=a.HEAD,scope='complete',held_shards=[1,2],artifacts=[]))
if __name__=='__main__':unittest.main()
