import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_saved_fit_functional as p
import torch

class SuffixFixture(unittest.TestCase):
    def test_margin(self):
        r={'positive':{'fitted':{'loss_delta':-.5}},'negative':{'fitted':{'loss_delta':-.2}}}
        self.assertAlmostEqual(p.margin(r,'fitted'),.3)
        r['negative']['fitted']=None;self.assertIsNone(p.margin(r,'fitted'))
    def test_cap(self):
        h=torch.ones((1,2,4),dtype=torch.bfloat16)
        self.assertTrue(p.cap(h,h,.125))
        self.assertFalse(p.cap(h,2*h,.125))
        with self.assertRaises(RuntimeError):p.cap(h,h.float(),.125)
    def test_disabled_gate(self):
        m=dict(contract=p.CONTRACT,run=p.RUN,head=p.HEAD,qualified=False,original_final=None,
            independent_bound_audit=None,fit_authorized=False,retained_training_authorized=False,admission=False)
        self.assertFalse(p.gate(m));m['qualified']=True
        with self.assertRaises((RuntimeError,TypeError)):p.gate(m)

    def make_native_fixture(self):
        from types import SimpleNamespace
        from torch import nn
        from vibeweights.causal_instruction import CausalInstructionAdapter
        from vibeweights.native_local_training import NativeLocalTrainingBoundary
        class Tiny(nn.Module):
            def __init__(self):
                super().__init__()
                self.model=nn.Module()
                self.model.layers=nn.ModuleList([nn.Linear(8,8),nn.Tanh(),nn.Linear(8,8)])
                self.embed=nn.Embedding(13,8);self.head=nn.Linear(8,13)
                self.fail=False;self.last_logits=None
                self.to(torch.bfloat16).eval().requires_grad_(False)
            def forward(self,input_ids,attention_mask,use_cache):
                if self.fail:raise RuntimeError('fixture native failure')
                self.assert_mask=bool(torch.equal(attention_mask,torch.ones_like(input_ids)) and not use_cache)
                z=self.embed(input_ids)
                for layer in self.model.layers:z=layer(z)
                self.last_logits=self.head(z)
                return SimpleNamespace(logits=self.last_logits)
        torch.manual_seed(435)
        m=Tiny();a=CausalInstructionAdapter(8,width=4,max_fraction=.125)
        t=NativeLocalTrainingBoundary(m,a,source_layer=0,target_layer=1,vocab_size=13,prefix_limit=16,
            native_dtype=torch.bfloat16,logits_dtype=torch.bfloat16)
        return m,a,t

    def test_actual_native_hook_and_aligned_logits(self):
        m,a,t=self.make_native_fixture()
        prompt=(1,2,3);target=(4,12)
        before={k:v.detach().clone() for k,v in a.state_dict().items()}
        model_before={k:v.detach().clone() for k,v in m.state_dict().items()}
        b=p.observe_loss(t,a,prompt,target)
        self.assertTrue(m.assert_mask)
        self.assertTrue(torch.equal(b['native'],b['actual']))
        self.assertEqual(b['realized'],0.)
        self.assertEqual(tuple(b['logits'].shape),(2,13))
        self.assertTrue(torch.equal(b['logits'],m.last_logits[0,len(prompt)-1:]))
        self.assertEqual(b['loss'],float(torch.nn.functional.cross_entropy(b['logits'].float(),torch.tensor(target))))
        q=b['native'].clone();i=len(prompt)-1
        q[0,i]=((q[0,i].float()*1.0625).to(torch.bfloat16))
        self.assertFalse(torch.equal(q,b['native']))
        direct=p.observe_loss(t,a,prompt,target,expected=(b['native'],b['delta'],b['actual']),replacement=q)
        self.assertTrue(torch.equal(direct['actual'],q))
        self.assertTrue(torch.equal(direct['original'],b['actual']))
        self.assertGreater(direct['realized'],0.)
        self.assertTrue(torch.equal(direct['logits'],m.last_logits[0,i:]))
        with torch.no_grad():a.output.weight.fill_(.01)
        try:
            fit=p.observe_loss(t,a,prompt,target)
            self.assertTrue(p.cap(fit['native'],fit['actual'],.125))
            self.assertTrue(torch.equal(fit['actual'],fit['original']))
            self.assertGreater(fit['realized'],0.)
        finally:
            with torch.no_grad():a.output.weight.copy_(before['output.weight'])
        self.assertTrue(all(torch.equal(v,before[k]) for k,v in a.state_dict().items()))
        self.assertTrue(all(torch.equal(v,model_before[k]) for k,v in m.state_dict().items()))
        self.assertTrue(all(v.grad is None for v in (*m.parameters(),*a.parameters())))
        self.assertTrue(all(not l._forward_hooks for l in m.model.layers))
        self.assertFalse(a._forward_pre_hooks)

    def test_native_hook_failure_cleanup_and_lease(self):
        m,a,t=self.make_native_fixture()
        prompt=(1,2,3);target=(4,12)
        b=p.observe_loss(t,a,prompt,target)
        with self.assertRaises(RuntimeError):
            p.observe_loss(t,a,prompt,target,replacement=b['native']*2)
        m.fail=True
        with self.assertRaisesRegex(RuntimeError,'fixture native failure'):
            p.observe_loss(t,a,prompt,target)
        m.fail=False
        self.assertTrue(t._lock.acquire(blocking=False))
        try:
            with self.assertRaisesRegex(RuntimeError,'exact native lease'):
                p.observe_loss(t,a,prompt,target)
        finally:t._lock.release()
        self.assertFalse(a._forward_pre_hooks)
        self.assertTrue(all(not l._forward_hooks for l in m.model.layers))
        again=p.observe_loss(t,a,prompt,target)
        self.assertEqual(again['loss'],b['loss'])
        self.assertTrue(torch.equal(again['logits'],b['logits']))

    def test_original_measurement_code_unchanged(self):
        import ast
        root=Path(__file__).resolve().parents[1]/'scripts'
        def functions(file):
            return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(file.read_text()).body if isinstance(n,ast.FunctionDef)}
        a=functions(root/'probe_phi_fitted_output_suffix.py');b=functions(root/'probe_phi_saved_fit_functional.py')
        for k in ('cap','observe_loss','save_capture','margin','execute','cold','main'):
            self.assertEqual(a[k],b[k],k)
if __name__=='__main__':unittest.main()
