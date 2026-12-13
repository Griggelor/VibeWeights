"""Separate fixed-row recovery of canceled reconciled dev338; original measurement unchanged."""
import argparse,hashlib,json,os
from pathlib import Path
from unittest.mock import patch
import probe_phi_exact_scope_binding as original
from probe_native_bootstrap_comparison import load_candidate,model_hash
ROOT=Path(__file__).resolve().parents[1]
CONTRACT='dev338-fixed-row-recovery-v1'
SOURCE='f9ecb4cf1bfa98f2890bd5a6b9e39762b1bf27fc'
CANCELED_RUN=49027138021
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source_check():
    b=Path(original.__file__).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==SOURCE,'exact immutable original dev338 source')
    original.preflight()
def partitions(split):
    rows=original.cohort(split)
    return [rows[i:i+2] for i in range(0,len(rows),2)]
def validate_rows(split,shard,rows):
    want=partitions(split)[shard]
    require(len(rows)==len(want) and all(all(x.get(k)==v for k,v in y.items()) and set(x['formats'])==set(original.FORMATS) and all(set(a)==set(original.ARMS) for a in x['formats'].values()) for x,y in zip(rows,want)),'exact row identities and complete fixed arms')
def summarize(rows):return {f:original.summarize(rows,f) for f in original.FORMATS}
def gates(s):return {f:{k:original.qualified(s[f],k) for k in ('free','score')} for f in original.FORMATS}
def read(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def bind_preheld(path,source):
    p=read(path);require(p['contract']==CONTRACT and p['cohort']==original.COHORT and p['source']==source and p['validation']['summary']==summarize(p['validation']['rows']) and p['gates']==gates(p['validation']['summary']) and p['training_steps']==0 and not p['admission'],'exact preheld aggregate')
    require([r['id'] for r in p['validation']['rows']]==[r['id'] for r in original.cohort('validation')],'complete validation before held')
    return sha(path)
def profile(torch):
    return dict(cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        capability=torch.backends.cpu.get_cpu_capability(),torch=torch.__version__,threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest(),
        runner=os.environ.get('RUNNER_NAME'),omp=os.environ.get('OMP_NUM_THREADS'),mkl=os.environ.get('MKL_NUM_THREADS'))
def shard(a,cold=False):
    import torch
    source_check();torch.set_num_threads(2);torch.manual_seed(original.SEED)
    require(a.split in ('validation','held') and 0<=a.shard<len(partitions(a.split)),'fixed shard')
    require(not cold or a.split=='held','original cold scope held only')
    source=original.dependencies(a.prior,a.transport);pre=bind_preheld(a.preheld,source) if a.split=='held' else None
    ids=[r['id'] for r in partitions(a.split)[a.shard]]
    receipt=dict(contract=CONTRACT,canceled_run=CANCELED_RUN,cohort=original.COHORT,split=a.split,shard=a.shard,row_ids=ids,source=source,profile=profile(torch),preheld_sha256=pre,training_steps=0,admission=False)
    if not cold:
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'attempt.json',receipt)
    else:
        require(read(a.output/'attempt.json')==receipt,'same-host exact attempt identity')
    model,tok,info=load_candidate('phi',offline=cold,expected=source)
    require(info==source,'exact original model source')
    # Only iteration partition changes. Original assess, prompts, generation,
    # scoring, grammar, arms, and per-row processing remain byte-identical.
    partitions_saved=partitions(a.split)[a.shard]
    with patch.object(original,'cohort',side_effect=lambda split:partitions_saved if split==a.split else ()):
        result=original.assess(model,tok,info,a.split)
    validate_rows(a.split,a.shard,result['rows'])
    require(model_hash(model)==info['state_sha256'] and result['summary']==summarize(result['rows']),'exact unchanged model and summary')
    record=dict(**receipt,status='COMPLETED',result=result)
    if cold:
        prior=read(a.output/'report.json');same=prior==record
        dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=sha(a.output/'report.json'),actual=record))
        require(same,'strict same-host shard cold')
    else:dump(a.output/'report.json',record)
def collect(folder,split,source=None,pre=None,cold=False,pre_folder=None):
    rows=[];receipts=[];parts=partitions(split)
    prefix='recovery-validation-' if split=='validation' else 'recovery-held-final-'
    require({x.name for x in folder.iterdir()}=={prefix+str(i) for i in range(len(parts))},'exact complete artifact set')
    if cold:require({x.name for x in pre_folder.iterdir()}=={'recovery-held-pre-'+str(i) for i in range(len(parts))},'exact held pre artifact set')
    for i,part in enumerate(parts):
        f=folder/(prefix+str(i));r=read(f/'report.json');a=read(f/'attempt.json')
        require(r['contract']==CONTRACT and r['cohort']==original.COHORT and r['canceled_run']==CANCELED_RUN and r['split']==split and r['shard']==i and r['row_ids']==[x['id'] for x in part] and r['status']=='COMPLETED' and r['preheld_sha256']==pre and r['training_steps']==0 and not r['admission'] and r['profile']['threads']==2,'exact shard binding')
        require(a=={k:v for k,v in r.items() if k not in ('status','result')},'exact attempt receipt')
        if source is None:source=r['source']
        require(r['source']==source,'exact common source')
        rr=r['result']['rows'];validate_rows(split,i,rr);require(r['result']['summary']==summarize(rr),'exact shard summary')
        if cold:
            p=pre_folder/('recovery-held-pre-'+str(i))
            require(all((p/k).read_bytes()==(f/k).read_bytes() for k in ('attempt.json','report.json')),'exact preserved pre-cold')
            require(read(f/'cold.json')==dict(cold_exact=True,report_sha256=sha(f/'report.json'),actual=r),'strict per-shard same-host cold')
        rows.extend(rr);receipts.append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f/'report.json'),profile=r['profile'],cold_sha256=sha(f/'cold.json') if cold else None))
    require([r['id'] for r in rows]==[r['id'] for r in original.cohort(split)],'complete ordered original cohort')
    return source,dict(rows=rows,summary=summarize(rows)),receipts
def aggregate_validation(a):
    source_check();source,v,receipts=collect(a.input,'validation')
    a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'preheld.json',dict(contract=CONTRACT,cohort=original.COHORT,source=source,validation=v,gates=gates(v['summary']),shards=receipts,training_steps=0,admission=False))
def aggregate_final(a):
    source_check();p=read(a.preheld);source=p['source'];pre=bind_preheld(a.preheld,source);source,h,receipts=collect(a.input,'held',source,pre,True,a.pre_input)
    hg=gates(h['summary']);vg=p['gates'];a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'preheld.json').write_bytes(a.preheld.read_bytes())
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',canceled_run=CANCELED_RUN,cohort=original.COHORT,source=source,validation=p['validation'],held=h,
        preheld_sha256=pre,validation_shards=p['shards'],held_shards=receipts,gates={f:{k:vg[f][k] and hg[f][k] for k in ('free','score')} for f in original.FORMATS},
        per_shard_same_host_cold_exact=True,single_host_study=False,original_run_status='cancelled',training_steps=0,admission=False,dev337_gate_waiver=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','run','cold','aggregate-validation','aggregate-final'))
    q.add_argument('--split',choices=('validation','held'));q.add_argument('--shard',type=int)
    for k in ('prior','transport','preheld','output','input','pre-input'):q.add_argument('--'+k,type=Path)
    a=q.parse_args();source_check()
    if a.phase=='check':print({s:[len(p) for p in partitions(s)] for s in ('validation','held')})
    elif a.phase=='aggregate-validation':aggregate_validation(a)
    elif a.phase=='aggregate-final':aggregate_final(a)
    else:shard(a,a.phase=='cold')
if __name__=='__main__':main()
