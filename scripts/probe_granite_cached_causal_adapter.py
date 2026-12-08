"""Native FP32 incremental causal adapter parity and resource probe.

Compare full-prefix recompute vs real Granite past_key_values plus
per-generation local projection cache. Same greedy tokens and bounded
native logit error required, no model or adapter training.
"""
import argparse,hashlib,json,time
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_granite_causal_instruction import (native,MODEL,REV,SOURCE,WIDTH,CAP,
    CausalInstructionAdapter,MAX_PREFIX,load_source,load_source_offline,eos_id,model_hash,tensor_hash,sha_file,dump,hidden,replacement)
from probe_granite_relation_distillation import encode
from vibeweights.causal_session import CausalAdapterSession

PRIOR_FILE='d7ee88394e82df77ffbc71d723651473ac66cd180589c3ba1624baf50207b175'
PRIOR_STATE='3bd489582b9b43a064eb53c3a127488b0c7b30b6c8c847676da056d19481412e'
PROMPTS=(('en','Which object is used to clamp a workpiece: a vise or a teapot? Return only its name.'),
         ('de','Welcher Gegenstand dient zum Entfernen von Fusseln: Fusselrolle oder Schreibtisch? Nur den Namen nennen.'),
         ('en','Return only the word amber.'),('de','Was ist 17 minus 8?'),
         ('en','Explain briefly why a wooden board can float on water.'),
         ('de','Nenne zwei typische Aufgaben in einer Werkstatt.'))
BUDGET=12;MAX_ERROR=.002;MAX_KL=.00001;SEED=311
COHORT=hashlib.sha256(json.dumps(PROMPTS,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def load_prior(path,dim):
    if sha_file(path)!=PRIOR_FILE:raise RuntimeError('prior file')
    a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    a.load_state_dict(load_file(path),strict=True)
    if model_hash(a)!=PRIOR_STATE:raise RuntimeError('prior state')
    return a.eval().requires_grad_(False)

@torch.no_grad()
def full(model,ids,adapter):
    tail=[];logits=[];_,ends=eos_id(model);start=time.perf_counter();processed=0
    for _ in range(BUDGET):
        scores=native(model,ids+tail,adapter=adapter,arm='ce')[-1]
        processed+=len(ids)+len(tail)
        logits.append(scores.detach().clone())
        token=int(scores.argmax());tail.append(token)
        if token in ends:break
    return tail,logits,time.perf_counter()-start,processed

@torch.no_grad()
def cached(model,ids,adapter):
    session=None if adapter is None else CausalAdapterSession(adapter)
    layers=model.model.layers;si=len(layers)//2-1;ti=len(layers)-6
    state={};handles=[];calls=[0,0];offset=0
    def source(_m,_args,out):
        calls[0]+=1;state['source']=hidden(out).detach()
    def target(_m,_args,out):
        calls[1]+=1;h=hidden(out)
        d=session.step(state['source'],h,offset=offset)
        return replacement(out,h+d)
    tail=[];logits=[];_,ends=eos_id(model);start=time.perf_counter();processed=0;past=None
    try:
        if session is not None:
            handles.append(layers[si].register_forward_hook(source))
            handles.append(layers[ti].register_forward_hook(target))
        chunk=ids
        for _ in range(BUDGET):
            if offset+len(chunk)>MAX_PREFIX:raise RuntimeError('cached native prefix budget')
            x=torch.tensor([chunk],dtype=torch.long)
            out=model(input_ids=x,attention_mask=torch.ones((1,offset+len(chunk)),dtype=torch.long),
                past_key_values=past,use_cache=True)
            past=out.past_key_values
            if past is None or not hasattr(past,'get_seq_length') or past.get_seq_length()!=offset+len(chunk):
                raise RuntimeError('native cache length')
            if session is not None and (session.tokens!=offset+len(chunk) or calls!=[len(tail)+1]*2):
                raise RuntimeError('adapter cache binding')
            scores=out.logits[0,-1].float()
            if not torch.isfinite(scores).all():raise RuntimeError('nonfinite native logits')
            logits.append(scores.detach().clone())
            processed+=len(chunk);offset+=len(chunk)
            token=int(scores.argmax());tail.append(token)
            if token in ends:break
            chunk=[token]
    finally:
        for h in handles:h.remove()
        if session is not None:session.close()
    return tail,logits,time.perf_counter()-start,processed

def compare(model,tok,adapter):
    rows=[];timings=[]
    for i,(lang,prompt) in enumerate(PROMPTS):
        ids=encode(tok,dict(language=lang,prompt=prompt),'plain')
        for arm,a in [('base',None),('adapter',adapter)]:
            # Alternate execution order to reduce warm-cache timing bias.
            if i%2:
                c=cached(model,ids,a);f=full(model,ids,a)
            else:
                f=full(model,ids,a);c=cached(model,ids,a)
            ft,fl,fs,fp=f;ct,cl,cs,cp=c
            errors=[];kls=[]
            for x,y in zip(fl,cl):
                errors.append(float((x-y).abs().max()))
                lp=x.log_softmax(-1);lq=y.log_softmax(-1)
                kls.append(float((lp.exp()*(lp-lq)).sum().clamp_min(0)))
            passed=ft==ct and len(fl)==len(cl) and max(errors)<=MAX_ERROR and max(kls)<=MAX_KL
            rows.append(dict(case=i,arm=arm,prompt=prompt,input_tokens=len(ids),full_tokens=ft,cached_tokens=ct,
                full_logit_hashes=[tensor_hash(x) for x in fl],cached_logit_hashes=[tensor_hash(x) for x in cl],
                max_abs_errors=errors,kl=kls,full_processed_tokens=fp,cached_processed_tokens=cp,parity=passed))
            timings.append(dict(case=i,arm=arm,full_seconds=fs,cached_seconds=cs))
    return rows,timings

def summarize(rows,timings):
    result={}
    for arm in ('base','adapter'):
        rs=[r for r in rows if r['arm']==arm];ts=[r for r in timings if r['arm']==arm]
        fs=sum(r['full_seconds'] for r in ts);cs=sum(r['cached_seconds'] for r in ts)
        result[arm]=dict(parity=sum(r['parity'] for r in rs),cases=len(rs),
            max_abs_error=max(max(r['max_abs_errors']) for r in rs),max_kl=max(max(r['kl']) for r in rs),
            full_processed_tokens=sum(r['full_processed_tokens'] for r in rs),
            cached_processed_tokens=sum(r['cached_processed_tokens'] for r in rs),
            full_seconds=fs,cached_seconds=cs,observed_speed_ratio=fs/cs)
    return result

def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev311-cached-causal-adapter-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_file=PRIOR_FILE,prior_state=PRIOR_STATE,training_steps=0,max_abs_error_gate=MAX_ERROR,max_kl_gate=MAX_KL,
        semantic_gain_pass=False,assimilation_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim)
        a=load_prior(prior,dim);(folder/'prior.safetensors').write_bytes(prior.read_bytes())
        rows,timings=compare(model,tok,a);s=summarize(rows,timings)
        unchanged=model_hash(model)==start and model_hash(a)==PRIOR_STATE
        report.update(status='COMPLETED',rows=rows,timings=timings,summary=s,
            source_and_adapter_unchanged=unchanged,technical_cache_gate=unchanged and all(r['parity'] for r in rows))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold core')
    a=load_prior(folder/'prior.safetensors',r['hidden_size'])
    rows,timings=compare(model,tok,a)
    exact=rows==r['rows'] and model_hash(model)==SOURCE and model_hash(a)==PRIOR_STATE
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows,timings=timings,summary=summarize(rows,timings)))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
