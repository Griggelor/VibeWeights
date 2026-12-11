"""Run the actual dev376 orchestration on an explicit tiny fixture, never Phi."""
import contextlib
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tests'))
import probe_phi_matched_contrastive_training as p
import probe_phi_bf16_native_transport as transport
from test_native_local_training_v08 import TinyDecoder

class FixtureTokenizer:
    def encode(self,text,add_special_tokens=False):
        return [{'red':4,'blue':5}[text]]
    def decode(self,ids,skip_special_tokens=True):
        return ' '.join({4:'red',5:'blue',12:''}.get(i,str(i)) for i in ids).strip()
    def apply_chat_template(self,messages,**kwargs):
        import torch
        h=hashlib.sha256(messages[0]['content'].encode()).digest()
        x=torch.tensor([[1+(c%10) for c in h[:3]]],dtype=torch.long)
        return {'input_ids':x,'attention_mask':torch.ones_like(x)}

class MatchedOrchestrationFixture(unittest.TestCase):
    def exercise(self,dtype):
        import torch
        from vibeweights.native_cached_language import CachedNativeGenerator
        old_threads=torch.get_num_threads()
        self.addCleanup(torch.set_num_threads,old_threads)
        torch.set_num_threads(2)
        def model():
            torch.manual_seed(335)
            m=TinyDecoder(dtype)
            # A small head avoids saturating the physical cap in this toy model.
            # Not a real Phi source or a substitute for real gradient evidence.
            with torch.no_grad():m.head.weight.mul_(.1)
            return m
        tok=FixtureTokenizer()
        info={'hidden_size':8,'eos':[12],'state_sha256':p.model_hash(model())}
        kw=dict(source_layer=0,target_layer=1,vocab_size=13,prefix_limit=64,
            native_dtype=dtype,logits_dtype=dtype)
        def load(*a,**k):
            m=model()
            self.assertEqual(p.model_hash(m),info['state_sha256'])
            return m,tok,info
        baseline={'source':info,'initial_adapter_sha256':p.model_hash(p.task.adapter(8)),
            'target_tokens':p.task.target_tokens(tok,info),
            'practice_tokens':{r['id']:list(p.encode(tok,r['prompt'])) for r in p.task.cohort('practice')}}
        m=model()
        gs={k:CachedNativeGenerator(m,adapter=a,execution='full-prefix',mode='midpoint',eos_ids=(12,),**kw)
            for k,a in [('base',None),('zero',p.task.adapter(8).eval().requires_grad_(False))]}
        rows=[]
        for row in p.task.cohort('validation'):
            arms={k:p.previous.generate(g,tok,info,row['prompt']) for k,g in gs.items()}
            if row['kind']=='rule':
                arms.update({'explicit-'+w:p.previous.generate(gs['base'],tok,info,p.task.explicit(row,w)) for w in ('a','b')})
            rows.append(dict(**row,arms=arms))
        baseline['validation']={'rows':rows,'summary':p.previous.baseline_summary(rows)}
        self.assertTrue(baseline['validation']['summary']['zero_exact'])
        # Fixture-only injected dependencies; production gate and real evidence remain untouched.
        with tempfile.TemporaryDirectory() as td, contextlib.ExitStack() as stack:
            root=Path(td)
            stack.enter_context(patch.object(p,'dependencies',return_value=(baseline,'fixture-only')))
            stack.enter_context(patch.object(p,'load_candidate',side_effect=load))
            stack.enter_context(patch.object(p,'model_args',return_value=kw))
            stack.enter_context(patch.object(transport,'logit_dtype',return_value=dtype))
            stack.enter_context(patch.dict(os.environ,{'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1'}))
            for method in p.METHODS:
                material=root/method;material.mkdir()
                for arm in p.ARMS:
                    d=material/f'trained-{method}-{arm}'
                    p.train(None,None,None,method,arm,d)
                    r=p.checked_receipt(d,baseline,'fixture-only',method,arm)
                    self.assertEqual(r['training_steps'],32)
                for split in ('validation','held'):
                    out=root/f'{method}-{split}';out.mkdir()
                    a=p.evaluate(None,None,None,method,split,material,out,False)
                    b=p.evaluate(None,None,None,method,split,material,out,True)
                    self.assertEqual(a,b)
                    self.assertEqual(a['training_steps'],0)
                    self.assertFalse(a['admission'])
                    self.assertTrue(a['source_and_material_unchanged'])
                    self.assertEqual(len(a['rows']),16 if split=='validation' else 20)
    def test_fp32_actual_orchestration(self):
        import torch
        self.exercise(torch.float32)
    def test_bf16_actual_orchestration(self):
        import torch
        self.exercise(torch.bfloat16)
if __name__=='__main__':unittest.main()
