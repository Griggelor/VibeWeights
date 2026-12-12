"""dev428: frozen training-set diagnostic, never validation/held inference or selection."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import probe_phi_fresh_frozen_assessment as core
import audit_phi_fresh_matched_epoch as independent
CONTRACT='dev428-frozen-practice-diagnostic-v1'
ROOT=Path(__file__).resolve().parents[1]
SHARDS=(0,1,2,3)
KEYS=core.KEYS
PINS={'scripts/probe_phi_fresh_frozen_assessment.py':'c15b731af56cf99713fe88a87608b03e99c8cc6d',
      'scripts/probe_phi_profile_matched_learning.py':'11ca86790f51c35eabe2f2bf71d19062b02db741'}
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def check():
    for name,pin in PINS.items():
        b=(ROOT/name).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact scoring/material boundary')
    review=core.gate()
    require(review is not None,'complete independent training audit')
    return review
def fixed(rows,shard):
    require(shard in SHARDS and len(rows)==16 and len({r['id'] for r in rows})==16
        and all(r['id'].startswith('practice-') and r['kind']=='rule' for r in rows),'practice only')
    return rows[shard*4:(shard+1)*4]
def correct(o,w):
    return o['terminated'] and re.fullmatch(re.escape(w)+r'[.!]?',' '.join(o['text'].casefold().split())) is not None
def summarize(rows):
    require(len(rows)==16 and len({r['id'] for r in rows})==16 and all(r['id'].startswith('practice-') for r in rows),'complete practice only')
    results={}
    for k in KEYS:
        world=k.split('-')[1];control=k.endswith('-control')
        t=[]
        for r in rows:
            want=r['controls' if control else 'labels'][world];other='blue' if want=='red' else 'red'
            f=r['forced'][k];base=r['forced']['base'];o=r['arms'][k]
            t.append(dict(id=r['id'],trained_target=want,free_correct=correct(o,want),
                uncorrupted_free_correct=correct(o,r['labels'][world]),
                preferred=f[want]['logp']>f[other]['logp'],
                uncorrupted_preferred=f[r['labels'][world]]['logp']>f[r['labels']['b' if world=='a' else 'a']]['logp'],
                base_preferred=base[want]['logp']>base[other]['logp'],
                target_delta=f[want]['logp']-base[want]['logp'],
                opposite_delta=f[other]['logp']-base[other]['logp'],
                margin_delta=(f[want]['logp']-f[other]['logp'])-(base[want]['logp']-base[other]['logp']),
                unchanged_tokens=o['tokens']==r['arms']['base']['tokens']))
        results[k]=dict(rows=t,free_correct=sum(x['free_correct'] for x in t),
            uncorrupted_free_correct=sum(x['uncorrupted_free_correct'] for x in t),
            preferred=sum(x['preferred'] for x in t),uncorrupted_preferred=sum(x['uncorrupted_preferred'] for x in t),
            base_preferred=sum(x['base_preferred'] for x in t),unchanged_tokens=sum(x['unchanged_tokens'] for x in t),
            mean_target_delta=statistics.mean(x['target_delta'] for x in t),mean_opposite_delta=statistics.mean(x['opposite_delta'] for x in t),
            mean_margin_delta=statistics.mean(x['margin_delta'] for x in t))
    return results
def evaluate(a):
    review,_=check()
    import torch
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_cached_language import CachedNativeGenerator
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2
        and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),'explicit inference profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport)
    require(pin==independent.PROFILE,'exact original profile')
    mat,pins=core.load_frozen(a.materials,b,review,old)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    args=old.model_args(model,info,logit_dtype(model,tok))
    zero=old.task.adapter(info['hidden_size']).eval().requires_grad_(False)
    require(model_hash(zero)==b['initial_adapter_sha256'],'exact zero state')
    gs={k:CachedNativeGenerator(model,adapter=v,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,v in {'base':None,'zero':zero,**mat}.items()}
    targets=old.task.target_tokens(tok,info);require(targets==b['target_tokens'],'exact target ABI')
    rows=[]
    for row in fixed(old.task.cohort('practice'),a.shard):
        free,forced={},{}
        for k,g in gs.items():
            free[k],forced[k]=old.score(g,tok,info,row,targets)
            require(free[k]['input_tokens']==b['practice_tokens'][row['id']],'exact original training prompt tokens')
        require(free['base']==free['zero'] and forced['base']==forced['zero'],'zero parity')
        rows.append(dict(**row,arms=free,forced=forced));print(row['id'],flush=True)
    require(model_hash(model)==info['state_sha256'] and model_hash(zero)==b['initial_adapter_sha256']
        and all(model_hash(v)==pins[k]['state_sha256'] for k,v in mat.items()),'frozen source and material')
    env=dict(cpu_model=next(l.split(':',1)[1].strip()
        for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),
        config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    return dict(contract=CONTRACT,status='COMPLETED',split='practice',shard=a.shard,source=info,cohort=b['cohort'],
        audit_sha256=core.sha(core.AUDIT),index_sha256=core.sha(core.INDEX),material=pins,environment=env,rows=rows,
        source_and_material_unchanged=True,training_steps=0,validation_model_read=False,held_model_read=False,
        matched_causal_interpretation_authorized=False,semantic_gain_pass=False,admission=False)
def aggregate(a):
    review,_=check();import probe_phi_profile_matched_learning as old
    b=independent.baseline(a.baseline);pins=core.final_pins(review)
    require({p.name for p in a.materials.iterdir()}=={f'practice-{i}{s}' for i in SHARDS for s in ('','-pre-cold')},'all eight original shard directories')
    rows=[];shards={}
    for i in SHARDS:
        pre=a.materials/f'practice-{i}-pre-cold';fin=a.materials/f'practice-{i}'
        require({p.name for p in pre.iterdir()}=={'report.json'} and {p.name for p in fin.iterdir()}=={'report.json','cold.json'},'exact original members')
        f=fin/'report.json';r=core.read(f);c=core.read(fin/'cold.json')
        require(f.read_bytes()==(pre/'report.json').read_bytes() and c==dict(cold_exact=True,report_sha256=core.sha(f),training_steps=0,actual=r),'strict cold')
        require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['split']=='practice' and r['shard']==i
            and r['cohort']==b['cohort'] and r['source']==b['source'] and r['material']==pins
            and r['audit_sha256']==core.sha(core.AUDIT) and r['index_sha256']==core.sha(core.INDEX)
            and r['source_and_material_unchanged'] and r['training_steps']==0
            and all(r[k] is False for k in ('validation_model_read','held_model_read','matched_causal_interpretation_authorized','semantic_gain_pass','admission')),'frozen practice only')
        want=fixed(old.task.cohort('practice'),i)
        require(len(r['rows'])==len(want),'complete shard')
        for x,w in zip(r['rows'],want):
            require({k:v for k,v in x.items() if k not in ('arms','forced')}==w and set(x['arms'])==set(x['forced'])=={'base','zero',*KEYS}
                and x['arms']['base']==x['arms']['zero'] and x['forced']['base']==x['forced']['zero']
                and all(o['input_tokens']==b['practice_tokens'][w['id']] for o in x['arms'].values()),'exact training rows and zero')
        rows.extend(r['rows']);shards[str(i)]=dict(report_sha256=core.sha(f),cold_sha256=core.sha(fin/'cold.json'),environment=r['environment'])
    a.output.mkdir(parents=True,exist_ok=False)
    core.dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',complete_practice_rows=16,
        free_generations=160,forced_targets=320,results=summarize(rows),shards=shards,
        audit_sha256=core.sha(core.AUDIT),index_sha256=core.sha(core.INDEX),cold_exact=True,training_steps=0,
        validation_model_read=False,held_model_read=False,matched_causal_interpretation_authorized=False,semantic_gain_pass=False,admission=False))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold','aggregate'))
    p.add_argument('--shard',type=int,choices=SHARDS)
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':check();print('qualified=true');return
    if a.phase=='aggregate':aggregate(a);return
    require(a.shard in SHARDS and a.output is not None,'explicit practice shard')
    r=evaluate(a)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False);core.dump(a.output/'report.json',r)
    else:
        f=a.output/'report.json';exact=r==core.read(f)
        core.dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=core.sha(f),training_steps=0,actual=r));require(exact,'strict cold')
if __name__=='__main__':main()
