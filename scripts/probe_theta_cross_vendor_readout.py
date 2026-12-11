"""dev404: independently hosted cross-vendor repeat of unchanged dev403 arithmetic."""
import argparse,math
from pathlib import Path
import probe_theta_fixed_order_readout as fixed
old=fixed.old
CONTRACT='dev404-fixed-order-cross-vendor-v1'
CORE='4e81eb4a481ffa173a9e80491f6b481aaf22a756'
REF='88cf0aa5b7cd9fd831fdbfde7792325b134557c7738e0efc26efac730a42f6d7'
AGG='b816b0d6a2b182dfdf531e8fb5ce4a33a24b6463befd05d26dc3887856ba405b'
RAW='2f3595a8d12426954d1d50e958042c478502b7de3bc7dd51ffed44475ba09fba'
REPLICAS=('r1','r2','r3')
def vendor(s):
    s=s.lower()
    return 'amd' if 'amd' in s or 'epyc' in s else 'intel' if 'intel' in s or 'xeon' in s else 'unknown'
def qualified(exact,models):
    return exact and {'amd','intel'}<=set(map(vendor,models))
def core():
    old.require(old.blob(Path(fixed.__file__))==CORE,'exact dev403 reference source')
def load(folder,name):
    # Recalculate numerical receipt fields with float-reduction tolerance
    # only; tensor hashes and cross-host reference comparisons remain exact.
    import torch
    from safetensors.torch import load_file
    old.require({p.name for p in folder.iterdir()}=={'report.json','trace.safetensors'},'exact result members')
    r=old.read(folder/'report.json');f=folder/'trace.safetensors'
    old.require(r['contract']==fixed.CONTRACT and r['status']=='COMPLETED' and r['replica']==name
        and r['state_sha256']==old.STATE and r['profile']==old.PROFILE and r['prior_pins']==fixed.PINS
        and r['fidelity_limit']==fixed.LIMIT and r['raw_sha256']==old.sha(f)
        and not r['admission'] and not r['historical_gate_waived'] and r['training_steps']==0,'exact original contract')
    s=load_file(str(f));cases=(*old.CASES,*fixed.FRESH)
    old.require(set(s)=={f'{i}.{k}' for i in range(len(cases)) for k in (*old.ORDER,'native')}
        and [(c['seed'],c['length']) for c in r['cases']]==list(cases),'complete original cases')
    for i,c in enumerate(r['cases']):
        old.require(c['same_process_exact'] and c['fresh']==(i>=len(old.CASES))
            and c['hashes']=={k:old.vector(s[f'{i}.{k}']) for k in old.ORDER}
            and c['native_hash']==old.vector(s[f'{i}.native']),'raw binding')
        old.require(all(torch.isfinite(s[f'{i}.{k}']).all() for k in (*old.ORDER,'native')),'finite tensors')
        v=fixed.metric(s[f'{i}.native'],s[f'{i}.delta']);q=c['fidelity']['native']
        old.require(v['exact']==q['exact'] and v['max_abs']==q['max_abs']
            and math.isclose(v['relative_l2'],q['relative_l2'],rel_tol=1e-12,abs_tol=1e-15)
            and v['relative_l2']<=fixed.LIMIT,'native numerical receipt')
        old.require(set(c['fidelity'])==({'native','one','two'} if i<len(old.CASES) else {'native'})
            and all(0<=q['relative_l2']<=fixed.LIMIT for q in c['fidelity'].values()),'prior fidelity bound')
    return r,s
def aggregate(folder,prior,out):
    import torch
    core()
    old.require(set(p.name for p in folder.iterdir())==set(REPLICAS),'all fixed replicas, no cherry picking')
    old.require(old.sha(prior/'aggregate'/'report.json')==AGG and old.sha(prior/'one'/'report.json')==REF
        and old.sha(prior/'one'/'trace.safetensors')==RAW,'exact audited dev403 originals')
    a=old.read(prior/'aggregate'/'report.json');r,x=load(prior/'one','one')
    old.require(a['prospective_profile_pass'] and a['all_stages_exact'] and a['distinct_cpu_models']
        and not a['admission'] and not a['historical_gate_waived'] and a['receipts']['one']==REF
        and all(vendor(s)=='intel' for s in a['cpu_models']),'scoped Intel reference only')
    rows={};models=list(a['cpu_models'])
    for name in REPLICAS:
        q,y=load(folder/name,name);models.append(q['cpu_model'])
        cases=[]
        for i,(seed,n) in enumerate((*old.CASES,*fixed.FRESH)):
            diff=[k for k in old.ORDER if not torch.equal(x[f'{i}.{k}'],y[f'{i}.{k}'])]
            old.require('source' not in diff and 'target' not in diff,'same actual inputs')
            cases.append(dict(seed=seed,length=n,different_stages=diff,first_difference=diff[0] if diff else None,
                delta=fixed.metric(x[f'{i}.delta'],y[f'{i}.delta'])))
        rows[name]=dict(cpu_model=q['cpu_model'],vendor=vendor(q['cpu_model']),cases=cases,
            report_sha256=old.sha(folder/name/'report.json'),all_stages_exact=all(not c['different_stages'] for c in cases))
    exact=all(v['all_stages_exact'] for v in rows.values())
    out.mkdir(parents=True,exist_ok=False)
    old.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',reference_report_sha256=REF,
        reference_aggregate_sha256=AGG,state_sha256=old.STATE,results=rows,cpu_models=models,
        vendors=sorted(set(map(vendor,models))),all_stages_exact=exact,cross_vendor_profile_pass=qualified(exact,models),
        historical_gate_waived=False,semantic_gain_pass=False,assimilation_pass=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    p.add_argument('--material',type=Path,required=True);p.add_argument('--weights',type=Path)
    p.add_argument('--prior',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args();core()
    if a.phase=='run':
        old.require(a.weights is not None and a.replica is not None,'explicit inputs')
        fixed.run(a.material,a.weights,a.replica,a.output)
    else:
        old.require(a.prior is not None,'explicit reference');aggregate(a.material,a.prior,a.output)
if __name__=='__main__':main()
