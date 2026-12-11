"""Actual frozen language rendering of formal results, not task solving."""
import argparse
import hashlib
import json
import time
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer,AutoModelForCausalLM
from probe_behavioral_teacher_relevance import MODELS
from probe_bootstrap_family_comparison import model_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.conditional_language import render_dialogue
from vibeweights.dialogue_learning import DialogueLearning
from vibeweights.knowledge import Access,KnowledgeLedger

# Each independent session uses a three-edge-free old/new transitive query.
CASES=((7,14,39,51,'en'),(11,28,44,63,'de'),(3,19,35,57,'en'),(16,25,42,60,'de'))
COHORT=hashlib.sha256(json.dumps(CASES,separators=(',',':')).encode()).hexdigest()
A=Access('output-research')
S='private:output-research'

def d(l,i):return DialogueLearning(l,A,scope=S,session='output-'+str(i))
def premise(dlg,slot,a,b,expected=None):
    t=dlg.turn(slot+'-'+str(a)+'-'+str(b),'user',f'Constructed formal premise: {a} before {b}.')
    return dlg.annotate(slot,a,b,turns=(t.id,),category='assumption',expected=expected)

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',choices=('qwen-small','qwen-larger'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    report={'contract':'dev295-conditional-output-v1','profile':a.model,'cohort':COHORT,
            'rows':[],'calls':[],'weight_updates':0,'full_l1_pass':False,'full_dl1_pass':False,'promotion':False}
    try:
        torch.set_num_threads(2);torch.manual_seed(295)
        mid,rev,pins=MODELS[a.model]
        path=Path(snapshot_download(mid,revision=rev,allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.jinja','README.md','LICENSE*']))
        if path.name!=rev:raise RuntimeError('source revision')
        files={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob('*')) if f.is_file()}
        if {k:v for k,v in files.items() if k.endswith('.safetensors')}!=pins:raise RuntimeError('source weights')
        tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
        start=model_hash(model);vocab=model.get_input_embeddings().num_embeddings
        report.update(model_id=mid,revision=rev,source_files=files,source_state_before=start)
        db=a.output/'knowledge.sqlite';old={}
        with KnowledgeLedger(db) as l:
            for i,(x,y,z,w,lang) in enumerate(CASES):
                dlg=d(l,i);premise(dlg,'p0',x,y);old[i]=premise(dlg,'p1',y,z).id
                if dlg.derive('initial-'+str(i),x,z)['record'] is None:raise RuntimeError('formal initial')
        def encode(prompt):
            x=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,
                add_generation_prompt=True,return_dict=True,return_tensors='pt',enable_thinking=False)
            if not torch.all(x['attention_mask']==1):raise RuntimeError('input ABI')
            return tuple(x['input_ids'][0].tolist())
        def decode(ids):return tok.decode(list(ids),skip_special_tokens=True)
        def generate(ids,limit):
            x=torch.tensor([ids],dtype=torch.long);began=time.monotonic()
            with torch.inference_mode():
                out=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=limit,
                    do_sample=False,use_cache=True)
            if tuple(out[0,:len(ids)].tolist())!=ids:raise RuntimeError('prefix')
            tail=tuple(out[0,len(ids):].tolist())
            report['calls'].append({'input_tokens':len(ids),'output_tokens':len(tail),'seconds':time.monotonic()-began})
            return tail
        # Every render reads from a reopened DB; host already performed the formal
        # derivation. No reasoning oracle runs during output or cold recall.
        def no_recompute(*args):raise RuntimeError('cold output must not recompute proof')
        verifier=DialogueLearning._verify
        def phase(corrected):
            DialogueLearning._verify=staticmethod(no_recompute)
            try:
                with KnowledgeLedger(db) as l:
                    for i,(x,y,z,w,lang) in enumerate(CASES):
                        dlg=d(l,i)
                        queries=((x,w,True),(x,z,False)) if corrected else ((x,z,True),(x,w,False))
                        for u,v,known in queries:
                            before=len(report['calls'])
                            result=render_dialogue(dlg,(u,v),encoder=encode,generator=generate,decoder=decode,
                                vocab_size=vocab,language=lang,allow_native_output=True,output_limit=64)
                            if len(report['calls'])!=before+1:raise RuntimeError('generation count')
                            if (result['semantic_unit']['status']=='VERIFIED_CONDITIONAL')!=known or not result['source_unchanged']:
                                raise RuntimeError('source status mismatch')
                            report['rows'].append({'case':i,'language':lang,'corrected':corrected,
                                'query':[u,v],'known':known,'result':result})
            finally:DialogueLearning._verify=staticmethod(verifier)
        phase(False)
        with KnowledgeLedger(db) as l:
            for i,(x,y,z,w,lang) in enumerate(CASES):
                dlg=d(l,i);premise(dlg,'p1',y,w,expected=old[i])
                if dlg.derive('corrected-'+str(i),x,w)['record'] is None:raise RuntimeError('formal correction')
        phase(True)
        with KnowledgeLedger(db) as l:
            if l.db.execute('PRAGMA integrity_check').fetchone()!=('ok',):raise RuntimeError('ledger integrity')
            if l.db.execute('PRAGMA foreign_key_check').fetchall():raise RuntimeError('foreign key integrity')
        after=model_hash(model)
        counts={'known':sum(r['known'] and r['result']['status']=='RELEASED' for r in report['rows']),
                'unknown':sum(not r['known'] and r['result']['status']=='RELEASED' for r in report['rows'])}
        report.update(status='COMPLETED',source_state_after=after,source_unchanged=after==start,
            counts=counts,generation_calls=len(report['calls']),ledger_sha256=sha_file(db),
            bounded_output_gate=after==start and len(report['calls'])==16 and counts['known']>=7 and counts['unknown']==8)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(a.output/'report.json',report)

if __name__=='__main__':main()
