"""Dev339: read-only actual local gradient diagnostic on frozen Phi.

Arbitrary synthetic target tokens only; no optimizer step or model/material
weight update. Not acquisition, retention, semantic qualification or admission.
"""
import argparse,hashlib,json,math
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_native_bootstrap_comparison import load_candidate,model_hash,sha_file,dump,read,require
from probe_phi_bf16_native_transport import logit_dtype
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_local_training import NativeLocalTrainingBoundary

SEED=339;WIDTH=64;CAP=.125
CASES=(('Return only the word maple.','copper'),
       ('Write only the word river.','stone'),
       ('Gib nur das Wort Birke aus.','wolke'),
       ('Schreibe nur das Wort Sand.','regen'))
PRIOR={'run':48352995638,'artifact':16310431214,
       'report.json':'43a8066adb96f5aebac35909a8307a89bf109e13b082147a0bcdc1f97d544cde',
       'cold.json':'16bf4ecf19a477ae10108e0cc780afced77a08e58e99e2c232d27f4a9c49f859'}
COHORT=hashlib.sha256(json.dumps([SEED,WIDTH,CAP,CASES,PRIOR],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def dependency(prior):
    for name in ('report.json','cold.json'):
        require(sha_file(prior/name)==PRIOR[name],'dev336 bytes')
    r,c=read(prior/'report.json'),read(prior/'cold.json')
    require(r['status']=='COMPLETED' and r['technical_full_prefix_gate']
        and r['source_and_material_unchanged'] and not r['admission']
        and c['cold_exact'] and c['training_steps']==0 and c['result']==r['result'],'dev336 final qualification')
    return r['source']


def adapter(dim):
    torch.manual_seed(SEED)
    return CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)


def encode(tok,text,target,info):
    x=tok.apply_chat_template([dict(role='user',content=text)],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=tuple(x['input_ids'][0].tolist());answer=tok.encode(target,add_special_tokens=False)
    require(x['input_ids'].shape[0]==1 and torch.all(x['attention_mask']==1)
        and 1<=len(answer)<=8 and tok.decode(answer).strip()==target
        and len(ids)+len(answer)<=64,'diagnostic token budget')
    return ids,tuple(answer+[info['eos'][0]])


@torch.no_grad()
def direct_loss(model,prompt,target,dtype):
    x=torch.tensor([prompt+target[:-1]],dtype=torch.long)
    y=torch.tensor(target,dtype=torch.long)
    logits=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits
    require(logits.dtype==dtype and logits.shape==(1,x.shape[1],model.config.vocab_size),'direct logit binding')
    selected=logits[0,len(prompt)-1:].float()
    require(selected.shape==(len(target),model.config.vocab_size) and torch.isfinite(selected).all(),'direct continuation alignment')
    return float(F.cross_entropy(selected,y))


def assess(model,tok,info,a):
    dtype=logit_dtype(model,tok);layers=model.model.layers
    b=NativeLocalTrainingBoundary(model,a,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,native_dtype=torch.bfloat16,logits_dtype=dtype,prefix_limit=64)
    before=model_hash(a);rows=[]
    for i,(prompt,target) in enumerate(CASES):
        ids,y=encode(tok,prompt,target,info);reference=direct_loss(model,ids,y,dtype)
        actual=b.inspect_gradient(ids,y)
        unchanged=model_hash(a)==before
        clean=all(p.grad is None for p in (*model.parameters(),*a.parameters())) and not any(l._forward_hooks for l in layers)
        passed=(math.isfinite(reference) and reference==actual['loss'] and actual['residual']==0
            and math.isfinite(actual['gradient_norm']) and actual['gradient_norm']>0
            and actual['parameter_gradient_norms']['output.weight']>0
            and actual['steps']==actual['local_parameters_updated']==actual['source_parameters_updated']==0
            and actual['target_tokens']==len(y) and unchanged and clean)
        rows.append(dict(case=i,prompt=prompt,synthetic_target=target,input_tokens=list(ids),target_tokens=list(y),
            direct_loss=reference,local=actual,local_unchanged=unchanged,no_grad_leak=clean,parity=passed))
        print('dev339 case',i,'read-only gradient',actual['gradient_norm'],flush=True)
    return dict(rows=rows,logits_dtype=str(dtype),training_steps=0)


def run(out,prior):
    source=dependency(prior);out.mkdir(parents=True,exist_ok=False)
    r=dict(contract='dev339-read-only-native-gradient-v1',cohort=COHORT,dependency=PRIOR,
        training_steps=0,admission=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        model,tok,info=load_candidate('phi',expected=source);r['source']=info
        a=adapter(info['hidden_size']);before=model_hash(a)
        f=out/'zero.safetensors';save_file(a.state_dict(),f)
        r['material']=dict(file_sha256=sha_file(f),state_sha256=before)
        result=assess(model,tok,info,a)
        frozen=model_hash(model)==info['state_sha256'] and model_hash(a)==before
        require(frozen,'source or material changed')
        r.update(status='COMPLETED',result=result,source_and_material_unchanged=frozen,
            technical_read_only_gradient_gate=len(result['rows'])==len(CASES) and all(row['parity'] for row in result['rows']))
    except Exception as exc:
        r.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(out/'report.json',r)


def cold(out,prior):
    source=dependency(prior);r=read(out/'report.json')
    require(r['status']=='COMPLETED' and r['source']==source and r['cohort']==COHORT,'cold report binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    a=adapter(info['hidden_size']);f=out/'zero.safetensors'
    require(sha_file(f)==r['material']['file_sha256'],'cold material bytes')
    a.load_state_dict(load_file(f),strict=True)
    require(model_hash(a)==r['material']['state_sha256'],'cold material state')
    result=assess(model,tok,info,a)
    exact=result==r['result'] and model_hash(model)==source['state_sha256'] and model_hash(a)==r['material']['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,result=result,training_steps=0))
    require(exact,'cold mismatch')


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':run(a.output,a.prior)
    else:cold(a.output,a.prior)

if __name__=='__main__':main()
