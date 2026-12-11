import sys,tempfile,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_segmented_recovery as p
class RecoveryTest(unittest.TestCase):
    def test_exact_prefix(self):
        old=[{'x':i} for i in range(28)]
        p.check_prefix(old[:16],old);p.check_prefix(old+[{'x':i} for i in range(28,32)],old)
        with self.assertRaises(RuntimeError):p.check_prefix(old[:15]+[{'x':99}],old)
        with self.assertRaises(RuntimeError):p.check_prefix(old,old[:27])
        with self.assertRaises(RuntimeError):p.check_prefix(old+[{}]*5,old)
    def test_missing_checkpoint_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):p.read_checkpoint(Path(d),[{}]*28,lambda f:'x')
    def test_tampered_checkpoint_refused(self):
        with tempfile.TemporaryDirectory() as d:
            q=Path(d);f=q/'checkpoint.safetensors';f.write_bytes(b'original')
            steps=[{'after':str(i)} for i in range(28)]
            data=dict(contract=p.CONTRACT,status='CHECKPOINT',progress_sha256=p.PROGRESS,manifest_sha256=p.MANIFEST,
                steps_completed=16,file_sha256=p.sha(f),state_sha256='15',progress=dict(steps=steps[:16],
                    training_steps=16,status='FAILED',method='contrastive',arm='b-control',held_model_read=False,admission=False))
            (q/'checkpoint.json').write_text(json.dumps(data))
            self.assertEqual(p.read_checkpoint(q,steps,lambda _: '15'),data)
            with self.assertRaises(RuntimeError):p.read_checkpoint(q,steps,lambda _: 'different')
            f.write_bytes(b'changed')
            with self.assertRaises(RuntimeError):p.read_checkpoint(q,steps,lambda _: '15')
