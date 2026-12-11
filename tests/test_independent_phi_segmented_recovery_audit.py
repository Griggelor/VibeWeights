import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_segmented_recovery as p
class RecoveryAuditTest(unittest.TestCase):
    def records(self):
        rows=[dict(before=str(i),after=str(i+1)) for i in range(32)]
        partial=dict(status='FAILED',training_steps=28,steps=rows[:28],source='fixed')
        c=dict(status='FAILED',training_steps=16,steps=rows[:16],source='fixed')
        cp=dict(contract='dev401-phi-segmented-recovery-v1',status='CHECKPOINT',progress_sha256=p.PARTIAL_PROGRESS,
            manifest_sha256=p.MANIFEST_SHA,steps_completed=16,progress=c,state_sha256='16')
        progress=dict(status='FAILED',training_steps=32,steps=rows,source='fixed')
        final=dict(progress,status='COMPLETED')
        return copy.deepcopy((partial,cp,progress,final))
    def test_exact_checkpoint_binding(self):
        r=self.records();p.bind_prefix(*r,'16')
    def test_changed_interrupted_prefix(self):
        r=self.records();r[0]['steps'][7]=dict(before='7',after='bad')
        with self.assertRaises(RuntimeError):p.bind_prefix(*r,'16')
    def test_wrong_checkpoint_state(self):
        with self.assertRaises(RuntimeError):p.bind_prefix(*self.records(),'wrong')
    def test_changed_checkpoint_metadata(self):
        r=self.records();r[1]['progress']['source']='other'
        with self.assertRaises(RuntimeError):p.bind_prefix(*r,'16')
    def test_incomplete_final(self):
        r=self.records();r[3]['training_steps']=31
        with self.assertRaises(RuntimeError):p.bind_prefix(*r,'16')
    def test_immutable_auditor(self):
        self.assertEqual(p.original.gitblob(Path(p.original.__file__).read_bytes()),p.AUDIT_BLOB)
