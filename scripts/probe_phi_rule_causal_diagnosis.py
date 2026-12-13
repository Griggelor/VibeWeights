"""dev344 retrospective frozen-material causal readout; never a new qualification."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from probe_native_bootstrap_comparison import load_candidate, model_hash, normalize, sha_file, dump, read, require
from probe_phi_local_fact_acquisition import verify_transport, encode
import probe_phi_local_rule_acquisition as original

SOURCE=original.SOURCE
PINS={
    'a-control.safetensors':'76af628b13ee5e2129fb1de25a681f035b727171073111261b1b9616bfc9bdca',
    'a.safetensors':'38a4765f39a023f50bad85b5dfa5b99dd15cb8ed9699d0d29d1ab98e1a15abb2',
    'b-control.safetensors':'b6759752549a6511540f72299496f4c31327c909c95a80f48814b6b6ec5a8655',
    'b.safetensors':'0f254107958e331e19f61fd674ab0c982a1289825e73b4d38961e394ab8eac8b',
    'cold.json':'42ed647374572a1009660e2834343f018fba669e0a3e82e826d8f1f7d6c46454',
    'preheld.json':'c57ea3ab2441df82c9d966c9eb7cd3f4ec0b1f450800597f184c7f561d3c8258',
    'pretraining.json':'5db2c02c1558f7bc25a518c6ecd34be64c67d27b02cefdfbeb16ae40b836ba72',
    'report.json':'4710e2698aee8eced011ebdfedb41ba6c5c57af0e3e042c0f9263b700b053ea0'}
CONTRACT='dev344-frozen-rule-causal-diagnosis-v1'


def cohort():
    original.preflight()
    rows={}
    for split in ('practice','validation','held'):
        # All practice, deterministic first four distinct balanced numbers
        # per family for each previously exposed evaluation split.
        numbers=original.NUMBERS[split] if split=='practice' else original.NUMBERS[split][:4]
        rows[split]=[r for r in original.cohort(split) if r['kind']=='rule' and r['number'] in numbers]
        require(len(rows[split])==2*len(numbers) and sum(n%2 for n in numbers)*2==len(numbers),'diagnostic cohort')
    require([len(v) for v in rows.values()]==[24,8,8],'diagnostic counts')
    return rows


def dependency(prior,transport):
    require(set(p.name for p in prior.iterdir())==set(PINS),'prior file set')
    for name,pin in PINS.items():
        require(sha_file(prior/name)==pin,'prior member '+name)
    r,p,t,c=(read(prior/name) for name in ('report.json','preheld.json','pretraining.json','cold.json'))
    require(r['status']=='COMPLETED' and r['cohort']==original.COHORT
        and not r['bounded_rule_gate'] and not r['admission'] and not r['dev337_gate_waiver']
        and r['source_unchanged'] and r['training_steps']==192 and c['training_steps']==0
        and c['cold_exact'] and r['source']==p['source']==t['source']==c['source']
        and r['source']['state_sha256']==SOURCE and r['source']==verify_transport(transport)
        and r['material']==p['material'] and r['validation']==p['validation']
        and r['pretraining_baseline']==t['baseline']==c['pretraining_baseline']
        and r['held']==c['held'] and r['held_baseline']==c['held_baseline']
        and set(r['material'])==set(original.TRAIN_ARMS),'prior negative contract')
    return r


def forced_target(prompt,target,first,score_next,measure):
    """Score only the supplied target, never feed a future token into its prediction.
    first is the already observed prompt-only native logit vector."""
    require(type(prompt) is tuple and bool(prompt) and type(target) is tuple and bool(target),'target sequence')
    parts=[]
    for i,token in enumerate(target):
        scores=first if i==0 else score_next(prompt+target[:i])
        parts.append(measure(scores,token))
    return dict(tokens=list(target),steps=parts,logp=sum(x['logp'] for x in parts))


def measure(scores,token):
    import torch
    require(scores.ndim==1 and 0<=token<scores.numel() and bool(torch.isfinite(scores).all()),'score ABI')
    s=scores.double()
    val=s[token]
    return dict(logp=float(val-torch.logsumexp(s,dim=0)),rank=1+int((s>val).sum()),
                margin=float(val-s.max()),logit=float(val))


def first_delta(scores,base):
    d=scores.double()-base.double()
    return dict(max_abs=float(d.abs().max()),rms=float(d.square().mean().sqrt()),
                argmax_equal=int(scores.argmax())==int(base.argmax()))


def capture(g,ids,limit):
    first=[]
    def observer(scores):
        if not first:
            first.append(scores)
    tokens,count=g.generate(ids,limit,observe=observer)
    require(len(first)==1 and bool(tokens) and count==sum(len(ids)+j for j in range(len(tokens))),
            'explicit full-prefix observation')
    return tokens,first[0],count


def target_tokens(tok,word,info):
    ids=tuple(tok.encode(word,add_special_tokens=False))
    require(bool(ids) and len(ids)<original.BUDGET and normalize(tok.decode(ids))==word.lower(),'target encoding')
    return ids+(info['eos'][0],)


def assess(model,tok,info,dtype,material):
    gs=original.generators(model,info,dtype,material)
    require(tuple(gs)==original.ARMS,'arm order')
    result={}
    for split,rows in cohort().items():
        out=[]
        for row in rows:
            ids=encode(tok,row['prompt'])
            targets={w:target_tokens(tok,w,info) for w in original.WORDS}
            capitals={w:target_tokens(tok,w.capitalize(),info)[0] for w in original.WORDS}
            require(len({x[0] for x in targets.values()})==2,'distinct target first tokens')
            arms={};base_first=None
            for arm,g in gs.items():
                tokens,scores,count=capture(g,ids,original.BUDGET)
                if arm=='base':
                    base_first=scores
                def next_score(prefix):
                    return capture(g,prefix,1)[1]
                forced={w:forced_target(ids,t,scores,next_score,measure) for w,t in targets.items()}
                arms[arm]=dict(free=dict(tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
                    terminated=tokens[-1] in info['eos'],processed_tokens=count),
                    forced=forced,capital_first={w:measure(scores,t) for w,t in capitals.items()},
                    delta=first_delta(scores,base_first))
                if arm=='zero':
                    require(arms[arm]==arms['base'],'base zero readout mismatch')
            out.append(dict(**row,input_tokens=list(ids),arms=arms))
            print(split,row['id'],flush=True)
        result[split]=out
    return result


def summarize(result):
    report={}
    for split,rows in result.items():
        s=dict(rows=len(rows),arms={},paired_free=0,paired_likelihood=0,control_paired_likelihood=0)
        for arm in original.ARMS:
            records=[]
            for row in rows:
                a=row['arms'][arm];world=arm[0] if arm in original.TRAIN_ARMS else 'a'
                gold=row['labels'][world];wrong=next(w for w in original.WORDS if w!=gold)
                target=row['controls'][world] if arm.endswith('-control') and split=='practice' else gold
                rec=a['forced'][gold]
                records.append(dict(correct=original.correct(a['free'],gold),
                    same_base=a['free']['tokens']==row['arms']['base']['free']['tokens'],
                    terminated=a['free']['terminated'],gold_nll=-rec['logp']/len(rec['tokens']),
                    trained_target_nll=-a['forced'][target]['logp']/len(a['forced'][target]['tokens']),
                    margin=rec['logp']-a['forced'][wrong]['logp'],first_rank=rec['steps'][0]['rank'],
                    max_delta=a['delta']['max_abs'],rms=a['delta']['rms']))
            s['arms'][arm]=dict(free_correct=sum(x['correct'] for x in records),
                token_identical_base=sum(x['same_base'] for x in records),
                terminated=sum(x['terminated'] for x in records),
                true_target_nll=mean(x['gold_nll'] for x in records),
                trained_target_nll=mean(x['trained_target_nll'] for x in records),
                mean_true_vs_wrong_logp=mean(x['margin'] for x in records),
                preferred_true=sum(x['margin']>0 for x in records),
                mean_first_rank=mean(x['first_rank'] for x in records),
                max_first_delta=max(x['max_delta'] for x in records),mean_first_rms=mean(x['rms'] for x in records))
        def pair(row,suffix):
            return all(row['arms'][w+suffix]['forced'][row['labels'][w]]['logp']>
                row['arms'][w+suffix]['forced'][row['labels']['b' if w=='a' else 'a']]['logp']
                for w in ('a','b'))
        s['paired_free']=sum(all(original.correct(row['arms'][w]['free'],row['labels'][w]) for w in ('a','b')) for row in rows)
        s['paired_likelihood']=sum(pair(row,'') for row in rows)
        s['control_paired_likelihood']=sum(pair(row,'-control') for row in rows)
        report[split]=s
    return report


def execute(prior,transport,offline=False):
    import torch
    from safetensors.torch import load_file
    from probe_phi_bf16_native_transport import logit_dtype
    r=dependency(prior,transport)
    model,tok,info=load_candidate('phi',offline=offline,expected=r['source'])
    dtype=logit_dtype(model,tok)
    material={}
    for arm in original.TRAIN_ARMS:
        a=original.adapter(info['hidden_size'])
        a.load_state_dict(load_file(str(prior/(arm+'.safetensors'))),strict=True)
        require(model_hash(a)==r['material'][arm]['state_sha256'],'saved adapter state')
        material[arm]=a.eval().requires_grad_(False)
    result=assess(model,tok,info,dtype,material)
    require(model_hash(model)==SOURCE and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in material.items()),
            'frozen material mutation')
    return dict(contract=CONTRACT,source=info,prior=PINS,cohort=original.COHORT,
        source_and_material_unchanged=True,training_steps=0,admission=False,
        semantic_gain_pass=False,dev337_gate_waiver=False,retrospective_only=True,
        status='COMPLETED',result=result,summary=summarize(result))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('prior','transport','output'):
        p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':
        print({k:len(v) for k,v in cohort().items()});return
    require(all(getattr(a,k) is not None for k in ('prior','transport','output')),'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(original.SEED)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        dump(a.output/'report.json',execute(a.prior,a.transport))
    else:
        saved=read(a.output/'report.json')
        actual=execute(a.prior,a.transport,offline=True)
        exact=actual==saved
        dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=sha_file(a.output/'report.json'),actual=actual))
        require(exact,'cold diagnostic mismatch')


if __name__=='__main__':
    main()
