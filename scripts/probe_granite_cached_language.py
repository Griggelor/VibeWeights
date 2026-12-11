"""Actual frozen Granite cached generator through existing NativeLanguageExpert.

Independent prompts and three explicit host diagnostic modes. Compare
against full native prefix, verify cleanup and repeatability; no learning.
"""
import argparse,json,hashlib,time
from pathlib import Path
import torch
from probe_granite_cached_causal_adapter import (load_prior,PRIOR_FILE,PRIOR_STATE,
    MODEL,REV,SOURCE,load_source,load_source_offline,native,eos_id,model_hash,tensor_hash,dump)
from probe_granite_relation_distillation import encode
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Signal

PROMPTS=(('en','Which tool is used to measure a right angle: a square or a scarf? Return only its name.'),
         ('de','Welches Werkzeug dient zum Prüfen eines Luftdrucks: Manometer oder Handtuch? Nur den Namen nennen.'),
         ('en','Return only the word silver.'),('de','Nenne zwei Dinge, die man in einem Garten findet.'))
MODES=('base','midpoint','self','shuffle')
BUDGET=12;MAX_ERROR=.002;MAX_KL=1e-5
COHORT=hashlib.sha256(json.dumps([PROMPTS,MODES],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def assess(model,tok,adapter):
    rows=[];timings=[]
    _,ends=eos_id(model);vocab=model.config.vocab_size
    layers=model.model.layers
    for i,(lang,prompt) in enumerate(PROMPTS):
        ids=tuple(encode(tok,dict(language=lang,prompt=prompt),'plain'))
        for mode in MODES:
            a=None if mode=='base' else adapter
            native_mode={'base':'ce','midpoint':'ce','self':'self-distill','shuffle':'shuffle'}[mode]
            g=CachedNativeGenerator(model,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
                vocab_size=vocab,eos_ids=tuple(sorted(ends)),adapter=a,mode='midpoint' if mode=='base' else mode)
            full=[];ref=[];processed=0
            start=time.perf_counter()
            for _ in range(BUDGET):
                s=native(model,list(ids)+full,adapter=a,arm=native_mode)[-1]
                ref.append(s.detach().clone());processed+=len(ids)+len(full)
                t=int(s.argmax());full.append(t)
                if t in ends:break
            fs=time.perf_counter()-start
            logits=[];start=time.perf_counter()
            generated,n=g.generate(ids,BUDGET,observe=logits.append)
            cs=time.perf_counter()-start
            # Existing language boundary transports numerical token proposals.
            e=NativeLanguageExpert('cached-native',g,vocab_size=vocab,input_limit=244,output_limit=BUDGET)
            p=e.forward((Signal('global','language:tokens',ids),))
            proposal=tuple(p[0].values)
            errors=[];kls=[]
            for x,y in zip(ref,logits):
                errors.append(float((x-y).abs().max()))
                lp=x.log_softmax(-1);lq=y.log_softmax(-1)
                kls.append(float((lp.exp()*(lp-lq)).sum().clamp_min(0)))
            passed=(tuple(full)==generated==proposal and len(ref)==len(logits)
                and max(errors)<=MAX_ERROR and max(kls)<=MAX_KL)
            rows.append(dict(case=i,mode=mode,input_tokens=len(ids),full_tokens=full,cached_tokens=list(generated),
                proposal_tokens=list(proposal),max_abs_errors=errors,kl=kls,full_processed_tokens=processed,
                cached_processed_tokens=n,full_hashes=[tensor_hash(x) for x in ref],
                cached_hashes=[tensor_hash(x) for x in logits],parity=passed))
            timings.append(dict(case=i,mode=mode,full_seconds=fs,cached_seconds=cs))
    return rows,timings

def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev312-native-cached-language-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_file=PRIOR_FILE,prior_state=PRIOR_STATE,training_steps=0,admission=False,semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model)
        if start!=SOURCE:raise RuntimeError('source pin')
        a=load_prior(prior,model.config.hidden_size)
        (folder/'prior.safetensors').write_bytes(prior.read_bytes())
        rows,timings=assess(model,tok,a)
        unchanged=model_hash(model)==start and model_hash(a)==PRIOR_STATE
        report.update(status='COMPLETED',rows=rows,timings=timings,source_and_adapter_unchanged=unchanged,
            technical_language_transport_gate=unchanged and all(r['parity'] for r in rows))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    a=load_prior(folder/'prior.safetensors',model.config.hidden_size)
    rows,timings=assess(model,tok,a);exact=rows==r['rows'] and model_hash(model)==SOURCE and model_hash(a)==PRIOR_STATE
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,timings=timings,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(312)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
