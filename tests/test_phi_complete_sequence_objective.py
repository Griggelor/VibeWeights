import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import torch
import probe_phi_complete_sequence_objective as a
from test_phi_saved_fit_functional import SuffixFixture
class AbsoluteFixture(unittest.TestCase):
    def test_metrics_and_ties(self):
        x=torch.tensor([[3.,2.,2.,1.],[0.,0.,0.,0.]],dtype=torch.bfloat16)
        m=a.metrics(x,2,0)
        self.assertEqual(m['target_rank_min'],2);self.assertEqual(m['target_ties'],2)
        self.assertEqual(m['best_rival_gap'],1.);self.assertFalse(m['target_top1'])
        self.assertEqual(a.metrics(x,0,1)['target_top1'],True)
    def test_dense_budget(self):
        h=torch.ones((1,2,8),dtype=torch.bfloat16);g=torch.ones_like(h);g[:,1:]=0
        for arm in a.ARMS:
            for f in a.FRACTIONS:
                d,q,r=a.candidate(h,h,g,1,.125,arm,f)
                self.assertTrue(r['cap_pass']);self.assertTrue(torch.equal(q[:,1:],h[:,1:]))
                self.assertGreater(r['changed'],0)
                if arm=='descent':self.assertLess(r['linear_prediction'],0)
                if arm=='ascent':self.assertGreater(r['linear_prediction'],0)
    def test_native_first_token_gradients(self):
        from torch import nn
        from vibeweights.native_local_training import NativeLocalTrainingBoundary
        m,adapter,_=SuffixFixture().make_native_fixture()
        class CausalMix(nn.Module):
            def forward(self,x):
                return (x.float().cumsum(dim=1)/torch.arange(1,x.shape[1]+1,dtype=torch.float32)[None,:,None]).to(x.dtype)
        m.model.layers[2]=nn.Sequential(m.model.layers[2],CausalMix()).eval().requires_grad_(False)
        t=NativeLocalTrainingBoundary(m,adapter,source_layer=0,target_layer=1,vocab_size=13,prefix_limit=16,native_dtype=torch.bfloat16,logits_dtype=torch.bfloat16)
        ids=(1,2,3);target=(4,12)
        b=a.suffix.observe_loss(t,adapter,ids,target)
        rival=int(b['logits'][0].float().masked_fill(torch.arange(13)==target[0],-torch.inf).argmax())
        for o in ('first-token-ce','eos-ce','complete-ce'):
            g,value=a.gradient(t,ids,target,b,o,rival)
            self.assertTrue(torch.isfinite(g).all())
            if o=='first-token-ce':self.assertEqual(int((g[:,3:]!=0).sum()),0)
            self.assertGreater(int((g[:,:3]!=0).sum()),0)
        self.assertFalse(adapter._forward_pre_hooks)
        self.assertTrue(all(not l._forward_hooks for l in m.model.layers))
    def test_disabled_gate(self):
        p=dict(contract=a.CONTRACT,original=a.ORIGINAL,qualified=False,independent_audit=None,fitting_authorized=False,retained_training_authorized=False,admission=False)
        self.assertFalse(a.gate(p));p['qualified']=True
        with self.assertRaises((RuntimeError,TypeError)):a.gate(p)
    def test_balanced_and_greedy(self):
        m,adapter,t=SuffixFixture().make_native_fixture()
        ids=(1,2,3);target=(4,12)
        b=a.suffix.observe_loss(t,adapter,ids,target);p=a.suffix.observe_loss(t,adapter,ids,(4,))
        self.assertTrue(a.prefix_equal(b,p,len(ids)))
        x=torch.ones_like(b['native']);self.assertTrue(torch.equal(a.balanced(x,-x),torch.zeros_like(x)))
        raw={};g=a.greedy(t,adapter,ids,target,b,b['actual'],p,(12,),raw,'fixture')
        self.assertIsNone(g['blocked_reason']);self.assertTrue(1<=len(g['tokens'])<=2)
        self.assertEqual(g['tokens'][0],int(raw['fixture.greedy.first.logits'][0].argmax()))
        if len(g['tokens'])==2:self.assertEqual(g['tokens'][1],int(raw['fixture.greedy.second.logits'][0].argmax()))
if __name__=='__main__':unittest.main()
