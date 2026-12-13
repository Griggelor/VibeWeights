import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_rule_recovery_assessment as a
class AuditFixture(unittest.TestCase):
    def test_exact_artifact_counts(self):
        self.assertEqual(len(a.names('validation')),31)
        self.assertEqual(len(a.names('final')),60)
        self.assertEqual(len(set(a.names('final'))),60)
        p=json.loads(a.PLAN.read_bytes());self.assertEqual(a.check_plan(p),p['scope']!='disabled')
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,scope='final',artifacts=[]))
    def test_independent_gate(self):
        s=dict(zero_exact=True,rule=16,text=4,text_retained=4,paired=14,control_paired=10,families={'0':[7,8],'1':[7,8]})
        self.assertTrue(a.gate(s,False));self.assertFalse(a.gate(dict(s,control_paired=11),False))
        self.assertFalse(a.gate(dict(s,text_retained=3),False))
        self.assertTrue(a.gate(dict(s,explicit_paired=14),True))
    def test_summary_and_receipt(self):
        w=a.training.cohort('validation')[0]
        def out(text):return dict(input_tokens=[1,2],tokens=[3,200020],text=text,terminated=True,processed_tokens=5)
        arms={'base':out('unknown'),'zero':out('unknown'),'a':out(w['labels']['a']),'b':out(w['labels']['b']),'a-control':out('unknown'),'b-control':out('unknown')}
        rows=[dict(**w,arms=arms)];s=a.summarize(rows,False)
        self.assertEqual(s['paired'],1);self.assertEqual(s['control_paired'],0)
        self.assertEqual(a.assess(dict(rows=rows,summary=s),[w],dict(eos=[200020,199999]),False,{}),6)
        with self.assertRaises(RuntimeError):a.assess(dict(rows=rows,summary=dict(s,paired=0)),[w],dict(eos=[200020,199999]),False,{})
if __name__=='__main__':unittest.main()
