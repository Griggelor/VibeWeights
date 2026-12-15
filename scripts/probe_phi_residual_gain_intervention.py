"""dev346: fixed, retrospective gain intervention on frozen dev343 material.
No optimizer, runtime routing, answer forcing or qualification.
"""
import argparse
from copy import deepcopy
from pathlib import Path
from statistics import mean

from probe_native_bootstrap_comparison import load_candidate, model_hash, sha_file, dump, read, require
from probe_phi_local_fact_acquisition import encode, model_args
import probe_phi_local_rule_acquisition as original
import probe_phi_rule_causal_diagnosis as diagnostic
import probe_phi_residual_observation as residual

CONTRACT='dev346-frozen-residual-gain-intervention-v1'
GAINS=(1,4,8)
ARMS=('base','zero',*(f'{arm}-x{gain}' for gain in GAINS for arm in original.TRAIN_ARMS))
PINS={'report.json':'948b9574f5f6e2728ae880920da38a6a3d8bea1d90ea5484a84a056190abcaf5',
      'cold.json':'fbe1da9dcdc0b58c624ad53ae33a19e4e25101b1da9931c67223b192550c9dec'}


def dependency(prior,transport,observed):
    r=diagnostic.dependency(prior,transport)
    require(set(p.name for p in observed.iterdir())==set(PINS),'observation file set')
    for name,pin in PINS.items():
        require(sha_file(observed/name)==pin,'observation pin '+name)
    o,c=read(observed/'report.json'),read(observed/'cold.json')
    require(o['contract']==residual.CONTRACT and o['status']=='COMPLETED'
        and o['source']==r['source'] and o['cohort']==original.COHORT
        and o['source_and_material_unchanged'] and o['training_steps']==0
        and not o['admission'] and not o['dev337_gate_waiver']
        and c['cold_exact'] and c['training_steps']==0
        and c['report_sha256']==PINS['report.json'] and c['actual']==o,'observation binding')
    require(o['summary']==residual.summarize(o['result']),'observation summary')
    require(all(v['all_prefix']['near_cap']==0 and v['all_prefix']['max_requested_utilization']<.125
                for split in o['summary'].values() for arm,v in split.items() if arm!='zero'),
            'observed prefix gain safety premise')
    return r,o


def scaled_material(parent,gain):
    """Clone; modify only the output projection. Original and cap untouched."""
    import torch
    require(type(gain) is int and gain in GAINS,'fixed gain')
    child=deepcopy(parent).eval().requires_grad_(False)
    with torch.no_grad():
        child.output.weight.mul_(gain)
    before=parent.state_dict();after=child.state_dict()
    require(set(before)==set(after) and 'output.weight' in before
        and all(torch.equal(after[k],before[k]*gain if k=='output.weight' else before[k])
                for k in before)
        and child.max_fraction==parent.max_fraction,'gain material scope')
    require(all(torch.isfinite(t).all() for t in after.values()),'gain finite')
    return child


def observe(g,ids,has_adapter):
    scores=[];physical=[]
    kwargs=dict(observe=scores.append)
    if has_adapter:kwargs['observe_residual']=physical.append
    tokens,count=g.generate(ids,1,**kwargs)
    require(len(scores)==len(tokens)==1 and count==len(ids),'native first-position contract')
    if has_adapter:
        require(len(physical)==1 and physical[0]['offset']==0 and physical[0]['shape'][1]==len(ids),'physical count')
        m=residual.metrics(physical[0])
        phys=dict(last=m[-1],max_requested=max(x['requested_utilization'] for x in m),
                  max_realized=max(x['realized_utilization'] for x in m))
    else:phys=None
    return list(tokens),scores[0],phys


def preferences(scores,targets):
    return {w:{variant:diagnostic.measure(scores,token) for variant,token in variants.items()}
            for w,variants in targets.items()}


def margin(arm,gold,other,variant='lower'):
    return arm['targets'][gold][variant]['logp']-arm['targets'][other][variant]['logp']


def summarize(result):
    report={}
    for split,rows in result.items():
        by_gain={}
        for gain in GAINS:
            s={'rows':len(rows)}
            for variant in ('lower','capital'):
                v={}
                for kind,suffix in (('learned',''),('control','-control')):
                    pairs=0;direction=[];effect=[];argmax=0
                    for row in rows:
                        a=row['arms'];m=[];delta=[]
                        for world,opposite in (('a','b'),('b','a')):
                            gold,other=row['labels'][world],row['labels'][opposite]
                            arm=a[f'{world}{suffix}-x{gain}']
                            mm=margin(arm,gold,other,variant)
                            m.append(mm)
                            delta.append(mm-margin(a['base'],gold,other,variant))
                            argmax+=int(arm['tokens']==a['base']['tokens'])
                        pairs+=int(all(x>0 for x in m))
                        direction.append(mean(m));effect.append(mean(delta))
                    v[kind]=dict(paired_preference=pairs,mean_opposite_world_margin=mean(direction),
                                 mean_margin_change_vs_base=mean(effect),argmax_equal_base=argmax)
                s[variant]=v
            for kind,suffix in (('learned',''),('control','-control')):
                aa=[row['arms'][f'{w}{suffix}-x{gain}'] for row in rows for w in ('a','b')]
                s[kind+'_physical']=dict(mean_last_realized=mean(a['physical']['last']['realized_utilization'] for a in aa),
                    max_prefix_realized=max(a['physical']['max_realized'] for a in aa),
                    mean_logit_rms=mean(a['delta']['rms'] for a in aa))
            by_gain[str(gain)]=s
        report[split]=by_gain
    return report


def execute(prior,transport,observed,offline=False):
    import torch
    from safetensors.torch import load_file
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    r,o=dependency(prior,transport,observed)
    model,tok,info=load_candidate('phi',offline=offline,expected=r['source'])
    dtype=logit_dtype(model,tok)
    parents={}
    for arm in original.TRAIN_ARMS:
        a=original.adapter(info['hidden_size'])
        a.load_state_dict(load_file(str(prior/(arm+'.safetensors'))),strict=True)
        require(model_hash(a)==r['material'][arm]['state_sha256'],'original material')
        parents[arm]=a.eval().requires_grad_(False)
    material={'zero':original.adapter(info['hidden_size']).eval().requires_grad_(False)}
    for gain in GAINS:
        for arm,a in parents.items():
            material[f'{arm}-x{gain}']=scaled_material(a,gain)
    hashes={k:model_hash(a) for k,a in material.items()}
    require(all(hashes[k+'-x1']==r['material'][k]['state_sha256'] for k in parents),'unit gain identity')
    args=model_args(model,info,dtype)
    gs={k:CachedNativeGenerator(model,adapter=a,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,a in {'base':None,**material}.items()}
    require(tuple(gs)==ARMS,'fixed arm order')
    result={}
    for split,rows in residual.cohort().items():
        stored={row['id']:row for row in o['result'][split]}
        require(set(stored)=={row['id'] for row in rows},'observed cohort IDs')
        out=[]
        for row in rows:
            ids=encode(tok,row['prompt'])
            old=stored[row['id']]
            require(list(ids)==old['input_tokens'],'native input binding')
            targets={w:{'lower':diagnostic.target_tokens(tok,w,info)[0],
                       'capital':diagnostic.target_tokens(tok,w.capitalize(),info)[0]} for w in original.WORDS}
            require(all(len({targets[w][v] for w in original.WORDS})==2 for v in ('lower','capital')),
                    'distinct target tokens')
            arms={};base_scores=None
            for arm,g in gs.items():
                tokens,scores,phys=observe(g,ids,arm!='base')
                if arm=='base':
                    base_scores=scores
                    require(tokens==old['base_tokens'],'base first-token replay')
                if arm=='zero':
                    require(tokens==old['arms']['zero']['tokens'] and torch.equal(scores,base_scores),'zero logit replay')
                if arm.endswith('-x1'):
                    require(tokens==old['arms'][arm[:-3]]['tokens'],'unit gain first-token replay')
                arms[arm]=dict(tokens=tokens,targets=preferences(scores,targets),physical=phys,
                               delta=diagnostic.first_delta(scores,base_scores))
            out.append(dict(id=row['id'],labels=row['labels'],input_tokens=list(ids),target_first_tokens=targets,arms=arms))
            print(split,row['id'],flush=True)
        result[split]=out
    require(model_hash(model)==original.SOURCE and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in parents.items())
            and all(model_hash(a)==hashes[k] for k,a in material.items()),'frozen materials')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=original.COHORT,
        observation_pins=PINS,gains=list(GAINS),material_hashes=hashes,source_and_material_unchanged=True,
        training_steps=0,admission=False,dev337_gate_waiver=False,retrospective_only=True,
        semantic_gain_pass=False,result=result,summary=summarize(result))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('prior','transport','observed','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':
        require(len(ARMS)==14 and len(set(ARMS))==14,'arm count')
        print({k:len(v) for k,v in residual.cohort().items()},ARMS);return
    require(all(getattr(a,k) is not None for k in ('prior','transport','observed','output')),'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(original.SEED)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        dump(a.output/'report.json',execute(a.prior,a.transport,a.observed))
    else:
        saved=read(a.output/'report.json');actual=execute(a.prior,a.transport,a.observed,offline=True)
        exact=actual==saved
        dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=sha_file(a.output/'report.json'),actual=actual))
        require(exact,'cold gain observation mismatch')


if __name__=='__main__':main()
