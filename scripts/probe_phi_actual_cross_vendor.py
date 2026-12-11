"""dev409: cross-vendor repeat of immutable dev406 actual Phi first-logit diagnostic."""
import argparse,math
from pathlib import Path
import probe_phi_actual_reference_readout as core
old=core.old
CONTRACT='dev409-phi-actual-cross-vendor-v1'
CORE='a45fb74168a06d162ac34f59d6617448cd8967f0'
AGG='a377b8ff1ba1fd3e62afb16d35d2471dd349c167cd72c658db4d449885569232'
REF='dfc87179d9ace1e4f1fc097b79c4a953e316680cdc9c87a6e24ccb700bdf6b2e'
RAW='8902602684302469529d5a4356af70c6108a3c367d2cddf4497b3f9a01ae3dba'
REPLICAS=('r1','r2','r3')
KEYS=(*core.FIELDS,*(f'logits.{k}' for k in core.ARMS))
REQUIRED=('source','target','reference_delta','logits.reference','logits.base')
require=core.require
def check_core():
    require(old.blob(Path(core.__file__))==CORE,'exact dev406 diagnostic')
def qualified(rows,models):
    return {'amd','intel'}<=set(map(core.cross.vendor,models)) and all(all(c['exact'][k] for k in REQUIRED)
        for v in rows.values() for c in v['cases'])
def metric_match(a,b):
    require(a['exact']==b['exact'] and a['max_abs']==b['max_abs'],'exact error receipt')
    if a['relative_l2'] is None:require(b['relative_l2'] is None,'zero reference')
    else:require(math.isclose(a['relative_l2'],b['relative_l2'],rel_tol=1e-12,abs_tol=1e-15),'floating metric arithmetic')
def load(folder,name):
    import torch
    r,s=core.load(folder,name)
    for i,q in enumerate(r['rows']):
        require(all(torch.isfinite(s[f'{i}.{k}']).all() for k in KEYS),'finite actual tensors')
        v=lambda k:s[f'{i}.{k}']
        metric_match(core.error(v('native_delta'),v('reference_delta')),q['readout_error'])
        metric_match(core.error(v('logits.native'),v('logits.reference')),q['full_logit_error'])
        metric_match(core.error(v('logits.native').double()-v('logits.base').double(),
            v('logits.reference').double()-v('logits.base').double()),q['effect_error'])
    return r,s
def aggregate(folder,prior,out):
    import torch
    check_core()
    require({p.name for p in folder.iterdir()}==set(REPLICAS),'all three prescribed hosts')
    require(core.sha_file(prior/'aggregate'/'report.json')==AGG and core.sha_file(prior/'one'/'report.json')==REF
        and core.sha_file(prior/'one'/'raw.safetensors')==RAW,'exact independently audited dev406 originals')
    g=core.read(prior/'aggregate'/'report.json');a,x=load(prior/'one','one')
    require(g['contract']==core.CONTRACT and g['status']=='COMPLETED' and g['receipts']['one']==REF
        and g['reference_sha256']==core.CROSS and g['restored_state_sha256']==old.STATE
        and not g['actual_first_logit_cross_vendor_pass'] and not g['distinct_vendors']
        and all(core.cross.vendor(s)=='intel' for s in g['cpu_models'])
        and len(g['cases'])==4 and all(all(c['exact'].values()) for c in g['cases'])
        and not g['full_sequence_qualified'] and not g['admission'] and not g['historical_gate_waived'],
        'prior scoped Intel result only')
    rows={};models=list(g['cpu_models'])
    for name in REPLICAS:
        b,y=load(folder/name,name);require(a['source']==b['source'],'same actual frozen source')
        models.append(b['cpu_model']);cases=[]
        for i,p in enumerate(core.PROMPTS):
            require(a['rows'][i]['input_tokens']==b['rows'][i]['input_tokens'],'same prompt token binding')
            exact={k:torch.equal(x[f'{i}.{k}'],y[f'{i}.{k}']) for k in KEYS}
            cases.append(dict(id=i,exact=exact,reference_delta_error=core.error(x[f'{i}.reference_delta'],y[f'{i}.reference_delta']),
                reference_logit_error=core.error(x[f'{i}.logits.reference'],y[f'{i}.logits.reference']),
                native_reference_logits_exact=torch.equal(y[f'{i}.logits.native'],y[f'{i}.logits.reference'])))
        rows[name]=dict(cpu_model=b['cpu_model'],report_sha256=core.sha_file(folder/name/'report.json'),cases=cases)
    out.mkdir(parents=True,exist_ok=False)
    core.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',reference_report_sha256=REF,reference_aggregate_sha256=AGG,
        restored_state_sha256=old.STATE,reference_sha256=core.CROSS,results=rows,cpu_models=models,
        vendors=sorted(set(map(core.cross.vendor,models))),actual_first_logit_cross_vendor_pass=qualified(rows,models),
        full_sequence_qualified=False,historical_gate_waived=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','run','aggregate'))
    for k in ('transport','weights','qualified','material','prior','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS);a=p.parse_args();check_core()
    if a.phase=='prepare':core.prepare(a.transport)
    elif a.phase=='run':
        try:core.execute(a.transport,a.weights,a.qualified,a.replica,a.output)
        except Exception as exc:
            a.output.mkdir(parents=True,exist_ok=True)
            core.dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',replica=a.replica,error_type=type(exc).__name__,error=str(exc),training_steps=0,admission=False))
            raise
    else:aggregate(a.material,a.prior,a.output)
if __name__=='__main__':main()
