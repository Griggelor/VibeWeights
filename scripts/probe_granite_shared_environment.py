"""Actual shared native language participants in existing Environment.

Host binds explicit diagnostic candidate instances. No semantic routing,
no training, no admission. The independent full-prefix transport reference
is used only by the verifier, never by the generator.
"""
import argparse,json,hashlib
from pathlib import Path
import torch
from probe_granite_cached_causal_adapter import (load_prior,PRIOR_FILE,PRIOR_STATE,
    MODEL,REV,SOURCE,load_source,load_source_offline,native,eos_id,model_hash,dump)
from probe_granite_relation_distillation import encode
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Environment,Signal,Limits
from vibeweights.abi import ContractError

PROMPTS=(('en','Which object is used to carry water: a pail or a scarf? Return only its name.'),
         ('de','Welches Werkzeug dient zum Abschneiden eines Fadens: Schere oder Krug? Nur den Namen nennen.'),
         ('en','Return only the word bronze.'),('de','Nenne zwei typische Tätigkeiten in einer Bibliothek.'))
BUDGET=12;GOAL=('global','language:proposal');REQUEST=('global','language:tokens')
COHORT=hashlib.sha256(json.dumps(PROMPTS,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def full(model,ids,adapter):
    tail=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores=native(model,list(ids)+tail,adapter=adapter,arm='ce')[-1]
        t=int(scores.argmax());tail.append(t)
        if t in ends:break
    return tuple(tail)

def make(model,adapter):
    layers=model.model.layers;_,ends=eos_id(model)
    return CachedNativeGenerator(model,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,eos_ids=tuple(sorted(ends)),adapter=adapter)

def assess(model,tok,adapter):
    rows=[];g0=make(model,None);g1=make(model,adapter)
    experts=[NativeLanguageExpert('base',g0,vocab_size=model.config.vocab_size,input_limit=244,output_limit=BUDGET),
             NativeLanguageExpert('candidate',g1,vocab_size=model.config.vocab_size,input_limit=244,output_limit=BUDGET)]
    limits=Limits(steps=2,rounds=2,signals=8)
    for i,(lang,prompt) in enumerate(PROMPTS):
        ids=tuple(encode(tok,dict(language=lang,prompt=prompt),'plain'));inputs=(Signal(*REQUEST,ids),)
        refs={'base':full(model,ids,None),'candidate':full(model,ids,adapter)}
        runs={}
        # No oracle information reaches either expert. The validators below
        # are transport diagnostics, not semantic answer validation.
        for mode in ('unverified','reference-only','deny','accept-all'):
            def verifier(snapshot,values):
                request=[s.values for s in snapshot if (s.scope,s.topic)==REQUEST]
                if request!=[ids]:return False
                if mode=='deny':return False
                if mode=='accept-all':return True
                return values==refs['candidate']
            env=Environment(experts,{} if mode=='unverified' else {GOAL:verifier})
            result=env.run(inputs,GOAL,limits=limits)
            proposals={h['source']:tuple(h['values']) for h in result['hypotheses']
                if (h['scope'],h['topic'])==GOAL}
            if result['faults'] or proposals!=refs or result['steps']!=2:
                raise RuntimeError('environment proposal binding')
            if mode in ('unverified','deny'):
                valid=result['status']=='STAGNATION' and result['value'] is None
            elif mode=='reference-only':
                valid=result['status']=='OK' and tuple(result['value'])==refs['candidate']
            else:
                distinct=refs['base']!=refs['candidate']
                valid=(result['status']=='CONFLICT' and result['value'] is None) if distinct else (
                    result['status']=='OK' and tuple(result['value'])==refs['candidate'])
            if not valid:raise RuntimeError('environment release contract')
            runs[mode]=result
        rejected=[]
        def observer(_):
            if rejected:return
            try:g1(ids,1)
            except ContractError:rejected.append(True)
            else:raise RuntimeError('shared native lease failed')
        a,_=g0.generate(ids,BUDGET,observe=observer)
        if not rejected or a!=refs['base'] or g1(ids,BUDGET)!=refs['candidate']:
            raise RuntimeError('shared lease recovery')
        rows.append(dict(case=i,prompt=prompt,refs=refs,runs=runs,cross_instance_busy_rejected=True,
            distinct_proposals=refs['base']!=refs['candidate']))
    # JSON-normalize tuples before exact cold comparison.
    return json.loads(json.dumps(rows,allow_nan=False))

def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev314-shared-native-environment-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_file=PRIOR_FILE,prior_state=PRIOR_STATE,training_steps=0,admission=False,
        semantic_gain_pass=False,autonomous_growth_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model)
        if start!=SOURCE:raise RuntimeError('source pin')
        a=load_prior(prior,model.config.hidden_size)
        (folder/'prior.safetensors').write_bytes(prior.read_bytes())
        rows=assess(model,tok,a)
        unchanged=model_hash(model)==start and model_hash(a)==PRIOR_STATE
        conflicts=sum(r['distinct_proposals'] for r in rows)
        report.update(status='COMPLETED',rows=rows,source_and_adapter_unchanged=unchanged,
            environment_runs=len(rows)*4,distinct_conflict_cases=conflicts,
            technical_environment_gate=unchanged and conflicts>0)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    a=load_prior(folder/'prior.safetensors',model.config.hidden_size)
    rows=assess(model,tok,a);exact=rows==r['rows'] and model_hash(model)==SOURCE and model_hash(a)==PRIOR_STATE
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(314)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
