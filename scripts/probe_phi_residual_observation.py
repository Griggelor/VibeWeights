"""dev345 read-only native residual utilization and BF16 rounding diagnosis."""
import argparse
from pathlib import Path
from statistics import mean
from probe_native_bootstrap_comparison import load_candidate, model_hash, sha_file, dump, read, require
from probe_phi_local_fact_acquisition import encode
import probe_phi_local_rule_acquisition as original
import probe_phi_rule_causal_diagnosis as prior_diagnostic

CONTRACT='dev345-native-residual-observation-v1'
ARMS=('zero',*original.TRAIN_ARMS)


def cohort():
    original.preflight()
    rows={}
    for split,n in (('practice',4),('validation',2),('held',2)):
        nums=original.NUMBERS[split][:n]
        require(sum(x%2 for x in nums)*2==n,'balanced diagnostic selection')
        rows[split]=[r for r in original.cohort(split) if r['kind']=='rule' and r['number'] in nums]
    require([len(v) for v in rows.values()]==[8,4,4],'residual cohort')
    return rows


def metrics(record):
    fields=('target_norm','requested_norm','realized_norm','rounding_error_norm',
        'changed_components','suppressed_components','requested_nonzero_components')
    require(record['shape'][0]==1 and all(len(record[k])==1 and len(record[k][0])==record['shape'][1] for k in fields),
            'residual observation shape')
    result=[]
    for h,d,a,e,c,s,n in zip(*(record[k][0] for k in fields)):
        require(h>=0 and d>=0 and a>=0 and e>=0 and 0<=s<=n<=record['shape'][2] and 0<=c<=record['shape'][2],'residual observation values')
        cap=h*record['max_fraction']
        require(a<=cap+1e-12 and d<=cap+1e-6,'residual observation cap')
        result.append(dict(requested_utilization=d/cap if cap else 0.,
            realized_utilization=a/cap if cap else 0.,rounding_relative=e/d if d else 0.,
            suppressed_components=s,requested_nonzero_components=n,changed_components=c))
    return result


def summarize(result):
    out={}
    for split,rows in result.items():
        out[split]={}
        for arm in ARMS:
            records=[r['arms'][arm]['metrics'] for r in rows]
            flat=[x for rr in records for x in rr]
            last=[rr[-1] for rr in records]
            def summary(rs):
                return dict(tokens=len(rs),mean_requested_utilization=mean(x['requested_utilization'] for x in rs),
                    max_requested_utilization=max(x['requested_utilization'] for x in rs),
                    mean_realized_utilization=mean(x['realized_utilization'] for x in rs),
                    max_realized_utilization=max(x['realized_utilization'] for x in rs),
                    near_cap=sum(x['requested_utilization']>=.99 for x in rs),
                    mean_relative_rounding=mean(x['rounding_relative'] for x in rs),
                    suppressed=sum(x['suppressed_components'] for x in rs),
                    requested_nonzero=sum(x['requested_nonzero_components'] for x in rs))
            out[split][arm]=dict(all_prefix=summary(flat),last_position=summary(last))
    return out


def execute(prior,transport,offline=False):
    from safetensors.torch import load_file
    from probe_phi_bf16_native_transport import logit_dtype
    r=prior_diagnostic.dependency(prior,transport)
    model,tok,info=load_candidate('phi',offline=offline,expected=r['source'])
    dtype=logit_dtype(model,tok)
    material={}
    for arm in original.TRAIN_ARMS:
        a=original.adapter(info['hidden_size'])
        a.load_state_dict(load_file(str(prior/(arm+'.safetensors'))),strict=True)
        require(model_hash(a)==r['material'][arm]['state_sha256'],'saved material state')
        material[arm]=a.eval().requires_grad_(False)
    gs=original.generators(model,info,dtype,material)
    result={}
    for split,rows in cohort().items():
        out=[]
        for row in rows:
            ids=encode(tok,row['prompt'])
            base=gs['base'].generate(ids,1)
            arms={}
            for arm in ARMS:
                observations=[]
                tokens,count=gs[arm].generate(ids,1,observe_residual=observations.append)
                require(len(observations)==1 and count==len(ids),'native observation count')
                obs=observations[0]
                require(obs['offset']==0 and obs['shape'][1]==len(ids),'native prefix observation')
                m=metrics(obs)
                if arm=='zero':
                    require((tokens,count)==base and all(x['changed_components']==0 and x['requested_nonzero_components']==0 for x in m),'zero exact residual')
                arms[arm]=dict(tokens=list(tokens),observation=obs,metrics=m)
            out.append(dict(id=row['id'],input_tokens=list(ids),base_tokens=list(base[0]),arms=arms))
            print(split,row['id'],flush=True)
        result[split]=out
    require(model_hash(model)==original.SOURCE and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in material.items()),'frozen source/material')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=original.COHORT,
        source_and_material_unchanged=True,training_steps=0,admission=False,dev337_gate_waiver=False,
        retrospective_only=True,semantic_gain_pass=False,result=result,summary=summarize(result))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('prior','transport','output'):p.add_argument('--'+k,type=Path)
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
        saved=read(a.output/'report.json');actual=execute(a.prior,a.transport,offline=True)
        exact=actual==saved
        dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=sha_file(a.output/'report.json'),actual=actual))
        require(exact,'cold observation mismatch')


if __name__=='__main__':main()
