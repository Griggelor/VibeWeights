"""Separate fixed one-row held recovery of canceled reconciled dev340.
Original source, validation bytes, thresholds and measurements stay unchanged.
"""
import argparse,hashlib,json,os
from pathlib import Path
from unittest.mock import patch
import probe_phi_field_binding_decomposition as original
from probe_native_bootstrap_comparison import load_candidate,model_hash
ROOT=Path(__file__).resolve().parents[1]
CONTRACT='dev340-fixed-held-row-recovery-v1'
SOURCE='b575a4c2d1da525a1244a81769f9cafe88c9534e'
CANCELED_RUN=49027194158
PREHELD_SHA='b74e4e0fc54a3e866958ef1fa6150b9c90f4bae41759910f09175e670d4e26ce'

def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def source_check():
    b=Path(original.__file__).read_bytes();require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==SOURCE,'exact immutable original dev340 source')
    original.preflight()
def validate_rows(split,rows,wanted):
    require(len(rows)==len(wanted) and all({k:v for k,v in x.items() if k!='modes'}==y and set(x['modes'])==set(original.MODES if y['task']=='fact' else ('value',)) and all(set(a)==set(original.ARMS) for a in x['modes'].values()) for x,y in zip(rows,wanted,strict=True)),'exact row identities and fixed modes/arms')
def summarize(rows):return {m:original.summarize(rows,m) for m in original.MODES}
def bind_preheld(path,source=None):
    require(sha(path)==PREHELD_SHA,'exact canceled original preheld bytes')
    p=read(path);require(p['cohort']==original.COHORT and p['training_steps']==0 and p['source']['state_sha256']==original.SOURCE and (source is None or p['source']==source),'exact preheld source')
    rows=p['validation']['rows'];validate_rows('validation',rows,original.cohort('validation'))
    require(p['validation']['summary']==summarize(rows) and p['gates']==original.gates(p['validation']['summary']),'original validation summary and gates')
    return p
def profile(torch):
    return dict(cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        capability=torch.backends.cpu.get_cpu_capability(),torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest(),runner=os.environ.get('RUNNER_NAME'),omp=os.environ.get('OMP_NUM_THREADS'),mkl=os.environ.get('MKL_NUM_THREADS'))
def shard(a,cold=False):
    import torch
    source_check();torch.set_num_threads(2);torch.manual_seed(original.SEED)
    parts=original.cohort('held');require(type(a.shard) is int and 0<=a.shard<len(parts),'one fixed held row')
    source=original.dependency(a.prior);bind_preheld(a.preheld,source)
    wanted=[parts[a.shard]]
    receipt=dict(contract=CONTRACT,canceled_run=CANCELED_RUN,cohort=original.COHORT,split='held',shard=a.shard,row_ids=[x['id'] for x in wanted],source=source,profile=profile(torch),preheld_sha256=PREHELD_SHA,training_steps=0,admission=False)
    if not cold:
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'attempt.json',receipt)
    else:require(read(a.output/'attempt.json')==receipt,'same-host exact attempt identity')
    model,tok,info=load_candidate('phi',offline=cold,expected=source);require(info==source,'exact original source')
    # Only iteration partition changes. Original native prompts, readout, scores,
    # resource accounting and all modes/arms remain byte-identical.
    with patch.object(original,'cohort',side_effect=lambda split:wanted if split=='held' else ()):
        result=original.assess(model,tok,info,'held')
    validate_rows('held',result['rows'],wanted)
    require(model_hash(model)==info['state_sha256'] and result['summary']==summarize(result['rows']),'exact unchanged model and summary')
    record=dict(**receipt,status='COMPLETED',result=result)
    if cold:
        before=read(a.output/'report.json');same=before==record
        dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=sha(a.output/'report.json'),actual=record))
        require(same,'strict same-host one-row cold')
    else:dump(a.output/'report.json',record)
def aggregate(a):
    source_check();p=bind_preheld(a.preheld);source=p['source'];wanted=original.cohort('held')
    require({x.name for x in a.input.iterdir()}=={f'dev340-held-final-{i}' for i in range(len(wanted))} and {x.name for x in a.pre_input.iterdir()}=={f'dev340-held-pre-{i}' for i in range(len(wanted))},'exact complete original held artifact sets')
    rows=[];receipts=[]
    for i,w in enumerate(wanted):
        f=a.input/f'dev340-held-final-{i}';q=a.pre_input/f'dev340-held-pre-{i}'
        require({x.name for x in f.iterdir()}=={'attempt.json','report.json','cold.json'} and {x.name for x in q.iterdir()}=={'attempt.json','report.json'},'exact shard members')
        r=read(f/'report.json');t=read(f/'attempt.json')
        require(r['contract']==CONTRACT and r['cohort']==original.COHORT and r['canceled_run']==CANCELED_RUN and r['split']=='held' and r['shard']==i and r['row_ids']==[w['id']] and r['status']=='COMPLETED' and r['preheld_sha256']==PREHELD_SHA and r['source']==source and r['training_steps']==0 and not r['admission'] and r['profile']['threads']==2,'exact shard binding')
        require(t=={k:v for k,v in r.items() if k not in ('status','result')} and all((q/k).read_bytes()==(f/k).read_bytes() for k in ('attempt.json','report.json')),'exact preserved pre-cold')
        rr=r['result']['rows'];validate_rows('held',rr,[w]);require(r['result']['summary']==summarize(rr),'exact shard summary')
        require(read(f/'cold.json')==dict(cold_exact=True,report_sha256=sha(f/'report.json'),actual=r),'strict per-row same-host cold')
        rows.extend(rr);receipts.append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f/'report.json'),profile=r['profile'],cold_sha256=sha(f/'cold.json')))
    validate_rows('held',rows,wanted)
    h=dict(rows=rows,summary=summarize(rows));vg=p['gates'];hg=original.gates(h['summary'])
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'preheld.json').write_bytes(a.preheld.read_bytes())
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',canceled_run=CANCELED_RUN,cohort=original.COHORT,source=source,validation=p['validation'],held=h,preheld_sha256=PREHELD_SHA,held_shards=receipts,gates={m:{k:vg[m][k] and hg[m][k] for k in ('free','score')} for m in original.MODES},per_shard_same_host_cold_exact=True,single_host_study=False,original_run_status='cancelled',original_validation_reused=True,training_steps=0,admission=False,dev337_gate_waiver=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','check-preheld','run','cold','aggregate'))
    q.add_argument('--shard',type=int)
    for k in ('prior','preheld','output','input','pre-input'):q.add_argument('--'+k,type=Path)
    a=q.parse_args();source_check()
    if a.phase=='check':print({'held_shards':len(original.cohort('held'))})
    elif a.phase=='check-preheld':bind_preheld(a.preheld,original.dependency(a.prior))
    elif a.phase=='aggregate':aggregate(a)
    else:shard(a,a.phase=='cold')
if __name__=='__main__':main()
