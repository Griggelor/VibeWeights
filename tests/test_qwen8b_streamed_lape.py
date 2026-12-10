import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_qwen8b_streamed_lape as p


class StreamTest(unittest.TestCase):
    def test_native_group_full_parity_and_release(self):
        import torch
        from torch import nn
        torch.manual_seed(363)
        a=nn.Sequential(nn.Linear(8,16,bias=False),nn.ReLU(),nn.Linear(16,4,bias=False)).to(dtype=torch.bfloat16).eval().requires_grad_(False)
        state={k:v.detach().clone() for k,v in a.state_dict().items()}
        with torch.device('meta'):
            b=nn.Sequential(nn.Linear(8,16,bias=False),nn.ReLU(),nn.Linear(16,4,bias=False)).to(dtype=torch.bfloat16).eval().requires_grad_(False)
        x=torch.randn(3,8).bfloat16()
        stream=p.TensorStream(b,('0','2'),lambda k:state[k].clone())
        with stream,torch.inference_mode():
            for _ in range(2):
                stream.begin();y=b(x)
                self.assertEqual(stream.end(),p.state_digest(state))
                self.assertTrue(torch.equal(y,a(x)))
                self.assertTrue(all(v.is_meta for v in b.parameters()))
        self.assertEqual(stream.handles,[])

    def test_incomplete_group_rejected(self):
        import torch
        from torch import nn
        with torch.device('meta'):
            b=nn.Sequential(nn.Linear(2,2),nn.Linear(2,2)).requires_grad_(False)
        with self.assertRaises(ValueError):p.TensorStream(b,('0',),lambda k:None)

    def test_failed_load_releases(self):
        import torch
        from torch import nn
        with torch.device('meta'):
            b=nn.Sequential(nn.Linear(2,2)).requires_grad_(False)
        def get(k):
            if k.endswith('bias'):raise ValueError('injected')
            return torch.ones(2,2)
        stream=p.TensorStream(b,('0',),get)
        with stream,torch.inference_mode():
            stream.begin()
            with self.assertRaises(ValueError):b(torch.ones(1,2))
        self.assertTrue(all(x.is_meta for x in b.parameters()))
        self.assertFalse(stream.loaded)


if __name__=='__main__':unittest.main()
