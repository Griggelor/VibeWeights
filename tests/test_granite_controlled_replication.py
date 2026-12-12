import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_granite_controlled_replication as p
class ReplicationTest(unittest.TestCase):
    def test_exact_core(self):
        self.assertTrue(p.check_core().is_file())
    def test_snapshot_tampering_and_context(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d);(f/'preheld.json').write_text('{}')
            r=dict(status='COMPLETED',preheld_sha256=p.sha(f/'preheld.json'),source_and_frozen_unchanged=True,
                admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
            (f/'report.json').write_text(json.dumps(r))
            env={'cpu_model':'test'}
            q=dict(contract=p.CONTRACT,phase='run',status='COMPLETED',environment=env,
                original_scorer=p.CORE,files=p.files(f),historical_gate_waived=False,admission=False)
            self.assertEqual(p.verify_pre(f,q,env),r)
            with self.assertRaises(RuntimeError):p.verify_pre(f,q,{'cpu_model':'other'})
            (f/'report.json').write_text('{}')
            with self.assertRaises(RuntimeError):p.verify_pre(f,q,env)
