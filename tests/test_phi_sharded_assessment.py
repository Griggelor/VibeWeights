import copy,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_sharded_assessment as p
class ShardTest(unittest.TestCase):
    def test_partition(self):
        for split,n in [('validation',4),('held',5)]:
            parts=[p.shard_rows(split,i) for i in p.SHARDS]
            self.assertTrue(all(len(x)==n for x in parts))
            self.assertEqual(sum(parts,[]),p.old.task.cohort(split))
    def test_unqualified(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            q=Path(d);m=q/'manifest.json'
            m.write_text(json.dumps(dict(contract='dev408-assessment-prerequisites-v1',qualified=False,
                original_run=p.recovery.ORIGINAL_RUN,recovery_run=p.recovery.RECOVERY_RUN,audit_sha256=None)))
            self.assertIsNone(p.gate(m,q/'audit.json'))
            (q/'audit.json').write_text('{}')
            with self.assertRaises(RuntimeError):p.gate(m,q/'audit.json')
    def test_projection(self):
        rows=[]
        for w in p.old.task.cohort('validation'):
            o=dict(text=w['labels']['a'],terminated=True)
            a={'base':o,'zero':o}
            if w['kind']=='text':a['bare-format-control']=o
            else:a.update({'explicit-'+k:dict(text=w['labels'][k],terminated=True) for k in ('a','b')})
            rows.append(dict(**w,arms=a))
        b=dict(validation=dict(rows=rows,summary=p.independent.summary(rows,True),bare_text_correct=4))
        v,fmt=p.projected_validation(b)
        self.assertEqual(v['summary'],b['validation']['summary'])
        self.assertEqual(fmt['historical_bare_text_correct'],4)
        self.assertTrue(all('bare-format-control' not in x['arms'] for x in v['rows']))
        self.assertEqual(b['validation']['bare_text_correct'],4)
        bad=copy.deepcopy(b);bad['validation']['rows'][-1]['arms']['unexpected']={}
        with self.assertRaises(RuntimeError):p.projected_validation(bad)
        bad=copy.deepcopy(b);bad['validation']['bare_text_correct']=3
        with self.assertRaises(RuntimeError):p.projected_validation(bad)
