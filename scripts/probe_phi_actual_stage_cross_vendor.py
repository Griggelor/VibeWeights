"""dev411: bounded independent-host repeat of exact dev410 stage trace."""
import argparse
from pathlib import Path
import probe_phi_actual_input_stage_trace as trace
core=trace.core;old=trace.old;require=trace.require
CONTRACT='dev411-actual-input-cross-vendor-stage-localization-v1'
CORE='b6e419510efad32a3125df4eef32122faff5116d'
AGG='534efc7fc15e96eeb5e0db1d8ec0f5e2bdba9c91cffd83fd8787a512a316516d'
REF='3a57ed945484c84facd3cf579f9002315b6d03e7f6126a616c4e6da89d73f7d6'
RAW='7355ea4928230d581f4fa2371a8bfaac5bc8303ba766fec208d409e75615a7bd'
REPLICAS=('r1','r2')
def check():
    trace.check_core()
    require(old.blob(Path(trace.__file__))==CORE,'exact dev410 trace source')
def compare(a,b,i):
    import torch
    diff=[k for k in old.ORDER if not torch.equal(a[f'{i}.{k}'],b[f'{i}.{k}'])]
    require('source' not in diff and 'target' not in diff,'identical actual inputs')
    return dict(id=i,first_difference=diff[0] if diff else None,different_stages=diff,
        delta_error=core.error(a[f'{i}.delta'],b[f'{i}.delta']))
def aggregate(folder,prior,historical,out):
    import torch
    check()
    hist=trace.pinned(historical)
    require(set(p.name for p in prior.iterdir())=={'aggregate','r1'},'exact audited AMD reference set')
    require(core.sha_file(prior/'aggregate'/'report.json')==AGG and core.sha_file(prior/'r1'/'report.json')==REF
        and core.sha_file(prior/'r1'/'trace.safetensors')==RAW,'exact original AMD stage evidence')
    g=core.read(prior/'aggregate'/'report.json');a,x=trace.load(prior/'r1','r1')
    require(g['contract']==trace.CONTRACT and g['status']=='COMPLETED' and g['vendors']==['amd']
        and g['receipts']['r1']==REF and not g['repaired_profile_qualified'] and not g['admission']
        and all(not row['different_stages'] for rows in g['pairs'].values() for row in rows),'AMD-only trace, not cross-vendor result')
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both prescribed new hosts')
    results={}
    for name in REPLICAS:
        b,y=trace.load(folder/name,name);vendor=core.cross.vendor(b['cpu_model'])
        cases=[]
        for i in range(len(core.PROMPTS)):
            row=compare(x,y,i)
            historical_match={v:torch.equal(y[f'{i}.delta'],t[f'{i}.reference_delta']) for v,t in hist.items()}
            native_match={v:torch.equal(y[f'{i}.native_delta'],t[f'{i}.native_delta']) for v,t in hist.items()}
            require(historical_match==b['cases'][i]['historical_reference_match'] and native_match==b['cases'][i]['historical_native_match'],'actual historical comparison')
            row.update(historical_reference_match=historical_match,historical_native_match=native_match)
            cases.append(row)
        results[name]=dict(cpu_model=b['cpu_model'],vendor=vendor,report_sha256=core.sha_file(folder/name/'report.json'),cases=cases)
    intel=[v for v in results.values() if v['vendor']=='intel']
    localized=bool(intel) and all(c['first_difference'] is not None and c['historical_reference_match']['intel']
        and not c['historical_reference_match']['amd'] for v in intel for c in v['cases'])
    out.mkdir(parents=True,exist_ok=False)
    core.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',amd_reference_report_sha256=REF,
        amd_aggregate_sha256=AGG,state_sha256=old.STATE,results=results,actual_intel_hosts=len(intel),
        historical_cross_vendor_difference_localized=localized,historical_gate_waived=False,
        repaired_profile_qualified=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('material','prior','historical','weights','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS);a=p.parse_args();check()
    if a.phase=='run':trace.run(a.historical,a.weights,a.replica,a.output)
    else:aggregate(a.material,a.prior,a.historical,a.output)
if __name__=='__main__':main()
