"""dev384: independently replay all original dev344 diagnostic rows in five disjoint cold shards."""
import argparse
from pathlib import Path
import probe_phi_rule_causal_diagnosis as original
import recover_phi_rule_diagnostic_cold as recovery
from probe_native_bootstrap_comparison import read,dump,sha_file,require
CONTRACT='dev384-exact-sharded-diagnostic-v1'
SHARDS=('practice-0','practice-1','practice-2','validation-0','held-0')

def partition():
    all_rows=original.cohort()
    result={}
    for split,rows in all_rows.items():
        for i in range(0,len(rows),8):
            result[f'{split}-{i//8}']={split:rows[i:i+8]}
    require(tuple(result)==SHARDS,'exact fixed partition')
    return result

def expected(saved,key):
    p=partition()[key];split=next(iter(p));ids=[r['id'] for r in p[split]]
    rows=[r for r in saved['result'][split] if r['id'] in ids]
    require([r['id'] for r in rows]==ids,'exact historical row order')
    return {split:rows}

def replay(prior,transport,diagnostic,key,out):
    import os,torch
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline cold')
    saved=recovery.validate(diagnostic)
    torch.set_num_threads(2);torch.manual_seed(original.original.SEED)
    # Use original unchanged execute/assess/native generators. Only restrict the row
    # enumeration. Every row still exercises all six arms and both forced targets.
    p=partition()[key]
    cohort=original.cohort
    try:
        original.cohort=lambda:p
        actual=original.execute(prior,transport,offline=True)
    finally:original.cohort=cohort
    expected_metadata={k:v for k,v in saved.items() if k not in ('result','summary')}
    metadata={k:v for k,v in actual.items() if k not in ('result','summary')}
    exact=metadata==expected_metadata and actual['result']==expected(saved,key)
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,shard=key,original_report_sha256=recovery.PIN,
        metadata_exact=metadata==expected_metadata,rows_exact=actual['result']==expected(saved,key),
        exact=exact,actual=actual,training_steps=0,admission=False))
    require(exact,'original diagnostic row or metadata mismatch')

def assemble(diagnostic,folder,out):
    saved=recovery.validate(diagnostic)
    require(set(p.name for p in folder.iterdir())==set(SHARDS),'exact complete shard set')
    rows={s:[] for s in original.cohort()};receipts={}
    metadata={k:v for k,v in saved.items() if k not in ('result','summary')}
    for key in SHARDS:
        p=folder/key/'report.json';r=read(p)
        require(set(x.name for x in p.parent.iterdir())=={'report.json'} and
            r['contract']==CONTRACT and r['shard']==key and r['original_report_sha256']==recovery.PIN
            and r['exact'] is True and r['metadata_exact'] is True and r['rows_exact'] is True
            and r['training_steps']==0 and r['admission'] is False,'complete exact shard receipt')
        a=r['actual']
        require({k:v for k,v in a.items() if k not in ('result','summary')}==metadata
            and a['result']==expected(saved,key)
            and a['summary']==original.summarize(a['result']),'independent shard recomputation')
        for s,values in a['result'].items():rows[s].extend(values)
        receipts[key]=sha_file(p)
    actual={**metadata,'result':rows,'summary':original.summarize(rows)}
    require(actual==saved,'exact complete original diagnostic reconstructed from every row')
    out.mkdir(parents=True,exist_ok=False)
    import shutil
    shutil.copyfile(diagnostic/'report.json',out/'report.json')
    dump(out/'cold.json',dict(cold_exact=True,training_steps=0,report_sha256=recovery.PIN,actual=actual))
    dump(out/'shards.json',dict(contract=CONTRACT,shards=receipts,
        original_report_sha256=recovery.PIN,complete_exact_replay=True,
        original_monolithic_run_waived=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('replay','assemble','check'))
    for k in ('prior','transport','diagnostic','shards','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--shard',choices=SHARDS)
    a=p.parse_args()
    if a.phase=='check':
        print({k:len(next(iter(v.values()))) for k,v in partition().items()});return
    if a.phase=='replay':replay(a.prior,a.transport,a.diagnostic,a.shard,a.output)
    else:assemble(a.diagnostic,a.shards,a.output)
if __name__=='__main__':main()
