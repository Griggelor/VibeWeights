import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_fresh_restart_pilot as p
class FreshCheckpointTest(unittest.TestCase):
    def test_roundtrip_and_reject(self):
        import torch
        a=torch.nn.Linear(3,2);h=p.model_hash(a)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'step-1';meta=dict(contract=p.CONTRACT,step_count=1,method='ce')
            p.persist(f,a,dict(meta,steps=[dict(after=h)]))
            with torch.no_grad():a.weight.zero_()
            self.assertEqual(p.restore(f,a,meta)['state_sha256'],h)
            self.assertEqual(p.model_hash(a),h)
            with self.assertRaises(RuntimeError):p.persist(f,a,dict(meta,steps=[dict(after=h)]))
            with self.assertRaises(RuntimeError):p.restore(f,a,dict(meta,method='contrastive'))
            (f/'state.safetensors').write_bytes(b'bad')
            with self.assertRaises(RuntimeError):p.restore(f,a,meta)

    def test_sync_failure_does_not_publish(self):
        import torch
        from unittest.mock import patch
        a=torch.nn.Linear(3,2);h=p.model_hash(a)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);f=root/'step-1'
            meta=dict(contract=p.CONTRACT,step_count=1,method='ce',steps=[dict(after=h)])
            with patch.object(p.os,'fsync',side_effect=OSError('injected sync failure')):
                with self.assertRaises(OSError):p.persist(f,a,meta)
            self.assertFalse(f.exists())
            self.assertEqual(list(root.iterdir()),[])
            p.persist(f,a,meta)
            self.assertEqual(p.model_hash(a),h)
            self.assertEqual(set(x.name for x in f.iterdir()),{'receipt.json','state.safetensors'})
    def test_rename_failure_does_not_publish(self):
        import torch
        from unittest.mock import patch
        a=torch.nn.Linear(3,2);h=p.model_hash(a)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);f=root/'step-1'
            meta=dict(contract=p.CONTRACT,step_count=1,method='ce',steps=[dict(after=h)])
            with patch.object(p.os,'rename',side_effect=OSError('injected rename failure')):
                with self.assertRaises(OSError):p.persist(f,a,meta)
            self.assertFalse(f.exists())
            self.assertEqual(list(root.iterdir()),[])
