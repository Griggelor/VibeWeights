import copy
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_fresh_frozen_assessment as p

class FrozenAssessmentTest(unittest.TestCase):
    def test_disabled_gate_and_mutations(self):
        p.check_cores()
        active=p.read(p.MANIFEST)
        self.assertEqual(p.plan(active), p.gate() is not None)
        m=dict(active,qualified=False,audit_sha256=None,index_sha256=None)
        self.assertIs(p.plan(m),False)
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); manifest=folder/'manifest.json';p.dump(manifest,m)
            self.assertIsNone(p.gate(manifest,folder/'audit.json',folder/'index.json'))
        for key,value in (('qualified',True),('scope','causal'),('admission',True),
                          ('matched_causal_interpretation_authorized',True),('audit_sha256','a'*64),
                          ('study_run',1)):
            q=copy.deepcopy(m);q[key]=value
            with self.assertRaises(RuntimeError):p.plan(q)

    def test_complete_fixed_shards(self):
        for split,n in (('validation',16),('held',20)):
            rows=[dict(id=str(i)) for i in range(n)]
            self.assertEqual([r for i in p.SHARDS for r in p.slice_shard(rows,split,i)],rows)
            with self.assertRaises(RuntimeError):p.slice_shard(rows[:-1],split,0)
            with self.assertRaises(RuntimeError):p.slice_shard(rows,split,4)
        with self.assertRaises(RuntimeError):p.slice_shard([{'id':'duplicate'}]*16,'validation',0)
