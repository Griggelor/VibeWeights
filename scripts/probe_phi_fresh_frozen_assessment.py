"""dev424: fail-closed, separate one-epoch frozen assessment; no causal claim."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

import audit_phi_fresh_matched_epoch as independent

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'evidence/v08-dev424-frozen-assessment.json'
AUDIT=ROOT/'evidence/v08-dev423-complete-audit.json'
INDEX=ROOT/'evidence/v08-dev417-original-artifacts.json'
CONTRACT='dev424-frozen-descriptive-assessment-v1'
PLAN='dev424-frozen-assessment-plan-v1'
SCOPE='descriptive-frozen-material-only'
CORES={'scripts/probe_phi_profile_matched_learning.py':'11ca86790f51c35eabe2f2bf71d19062b02db741',
       'scripts/probe_phi_local_rule_acquisition.py':'c8f6775c02e1545eb146b409f69bd0f4222ff939',
       'scripts/audit_phi_fresh_matched_epoch.py':'6c65f1a799f0ceb0d221aa416bbbc84a3d7a9869'}
SPLITS=('validation','held')
SHARDS=(0,1,2,3)
METHODS=('ce','contrastive')
ARMS=('a','b','a-control','b-control')
KEYS=tuple(m+'-'+a for m in METHODS for a in ARMS)
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return independent.file_sha(p)
def dump(p,r):p.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def check_cores():
    for name,pin in CORES.items():
        b=(ROOT/name).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin,'exact scoring/audit source')
def plan(m):
    require(set(m)=={'contract','qualified','scope','study_run','study_head','audit_sha256','index_sha256',
                     'matched_causal_interpretation_authorized','admission'}
        and m['contract']==PLAN and type(m['qualified']) is bool and m['scope']==SCOPE
        and m['study_run']==independent.RUN and m['study_head']==independent.HEAD
        and m['matched_causal_interpretation_authorized'] is False and m['admission'] is False,
        'separate prospective descriptive assessment only')
    if not m['qualified']:
        require(m['audit_sha256'] is None and m['index_sha256'] is None,'disabled manifest has no pretend pins')
    else:
        require(independent.digest(m['audit_sha256']) and independent.digest(m['index_sha256']),'exact complete audit and index pins')
    return m['qualified']
def gate(manifest=MANIFEST,audit=AUDIT,index=INDEX):
    check_cores()
    m=read(manifest)
    if not plan(m):
        require(not audit.exists() and not index.exists(),'disabled candidate must not imply complete audit')
        return None
    require(sha(audit)==m['audit_sha256'] and sha(index)==m['index_sha256'],'exact independently reviewed receipt and API index')
    r=read(audit);records=independent.check_index(read(index))
    require(r['contract']=='dev423-independent-dev417-prefix-audit-v1' and r['status']=='COMPLETED'
        and r['original_run']==independent.RUN and r['original_head']==independent.HEAD
        and r['actual_saved_updates']==128 and r['material_tensors_checked']==896
        and r['complete_saved_training_audit'] is True and set(r['arms'])==set(KEYS)
        and set(r['matched_prefix_comparisons'])=={m+'-'+a+'__'+b for m in METHODS for a,b in (('a','b-control'),('b','a-control'))}
        and all(r[k] is False for k in ('matched_causal_interpretation_authorized','raw_gradient_or_model_reexecution',
             'cross_host_training_profile_qualified','assessment_authorized','historical_recovery','admission')),
        'complete separate fresh-study audit, not a causal qualification')
    for key,v in r['arms'].items():
        require(v['updates']==16 and len(v['segments'])==2 and independent.digest(v['final_state']),
                'all complete arms')
        for s,(start,end) in enumerate(((1,8),(9,16))):
            q=v['segments'][s];rec=records['fresh-'+key+'-'+('first','second')[s]]
            require(q['id']==rec['id'] and q['zip_sha256']==rec['digest'][7:]
                and independent.digest(q['done_sha256']) and [x['step'] for x in q['states']]==list(range(start,end+1))
                and all(independent.digest(x['state_sha256']) and independent.digest(x['file_sha256']) for x in q['states']),
                'complete audited original segment pins')
        require(v['segments'][1]['states'][-1]['state_sha256']==v['final_state'],'final state binding')
    return r,records
def slice_shard(rows,split,shard):
    require(split in SPLITS and shard in SHARDS and len(rows)==(16 if split=='validation' else 20)
        and len({r['id'] for r in rows})==len(rows),'fixed whole original cohort')
    n=len(rows)//4
    return rows[n*shard:n*(shard+1)]
def projected_validation(b):
    v=b['validation']
    require(set(v)=={'rows','summary','bare_text_correct'} and len(v['rows'])==16,'original validation schema')
    rows=[];bare=[]
    for r in v['rows']:
        a=r['arms']
        if r['kind']=='text':
            require(set(a)=={'base','zero','bare-format-control'},'exact historical neutral arms')
            bare.append(a['bare-format-control'])
        else:require(set(a)=={'base','zero','explicit-a','explicit-b'},'exact historical rule arms')
        rows.append(dict(r,arms={k:x for k,x in a.items() if k!='bare-format-control'}))
    require(len(bare)==4,'preserve original format-control evidence')
    return rows
def final_pins(r):
    return {k:dict(artifact_id=v['segments'][1]['id'],zip_sha256=v['segments'][1]['zip_sha256'],
                   done_sha256=v['segments'][1]['done_sha256'],
                   file_sha256=v['segments'][1]['states'][-1]['file_sha256'],
                   state_sha256=v['final_state'],environment=v['environment']) for k,v in r['arms'].items()}
def load_frozen(folder,b,review,old):
    from safetensors.torch import load_file
    from probe_native_bootstrap_comparison import model_hash
    pins=final_pins(review);mat={}
    require({p.name for p in folder.iterdir()}=={f"github-actions-artifact-{v['artifact_id']}.zip" for v in pins.values()},
            'exact eight final original ZIPs, not converted old receipts')
    for m in METHODS:
        for arm in ARMS:
            key=m+'-'+arm;p=pins[key]
            with independent.checked_zip(folder/f"github-actions-artifact-{p['artifact_id']}.zip",p['zip_sha256']) as z:
                require(set(z.namelist())=={'done.json',*(f'step-{i}/{n}' for i in range(9,17)
                            for n in ('receipt.json','state.safetensors'))},'exact original second segment')
                done=independent.j(z,'done.json');raw=z.read('step-16/state.safetensors');q=independent.j(z,'step-16/receipt.json')
                require(independent.sha(z.read('done.json'))==p['done_sha256'] and independent.sha(raw)==p['file_sha256']
                    and independent.state_hash(raw)==p['state_sha256'] and done['environment']==p['environment']
                    and done['source']==b['source'] and done['method']==m and done['arm']==arm
                    and done['step_count']==16 and done['segment']==2 and done['source_unchanged']
                    and done['initial_adapter_sha256']==b['initial_adapter_sha256']
                    and all(done[k] is False for k in ('historical_recovery','held_model_read','assessment_authorized','admission'))
                    and independent.check_steps(done['steps'],b,m,arm,16)==p['state_sha256'],'exact final original state and receipt chain')
                common={k:v for k,v in done.items() if k not in ('status','segment','step_count','steps','source_unchanged')}
                require(q==dict(common,step_count=16,steps=done['steps'],file_sha256=p['file_sha256'],state_sha256=p['state_sha256']),
                        'exact last checkpoint receipt')
                with tempfile.TemporaryDirectory() as d:
                    f=Path(d)/'state.safetensors';f.write_bytes(raw)
                    a=old.task.adapter(b['source']['hidden_size'])
                    a.load_state_dict(load_file(str(f)),strict=True)
                require(model_hash(a)==p['state_sha256'],'exact loaded final adapter')
                mat[key]=a.eval().requires_grad_(False)
    return mat,pins
def evaluate(a):
    g=gate();require(g is not None,'BLOCKED: complete independently audited study and explicit descriptive activation required')
    import torch
    import probe_phi_profile_matched_learning as old
    from probe_native_bootstrap_comparison import model_hash,load_candidate
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_cached_language import CachedNativeGenerator
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline frozen execution')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==2
        and torch.get_num_interop_threads()==1 and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items()),
        'exact declared inference profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport)
    require(pin==independent.PROFILE,'exact original profile')
    review,_=g
    mat,pins=load_frozen(a.materials,b,review,old)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    dtype=logit_dtype(model,tok);args=old.model_args(model,info,dtype)
    zero=old.task.adapter(info['hidden_size']).eval().requires_grad_(False)
    require(model_hash(zero)==b['initial_adapter_sha256'],'exact zero adapter')
    gs={k:CachedNativeGenerator(model,adapter=v,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,v in {'base':None,'zero':zero,**mat}.items()}
    targets=old.task.target_tokens(tok,info);require(targets==b['target_tokens'],'exact target ABI')
    expected={r['id']:r for r in projected_validation(b)};rows=[];br=[]
    for row in slice_shard(old.task.cohort(a.split),a.split,a.shard):
        free,forced={},{}
        for k,g in gs.items():free[k],forced[k]=old.score(g,tok,info,row,targets)
        require(free['base']==free['zero'] and forced['base']==forced['zero'],'exact zero parity')
        arms={k:free[k] for k in ('base','zero')}
        if row['kind']=='rule':
            arms.update({'explicit-'+w:old.previous.generate(gs['base'],tok,info,old.task.explicit(row,w)) for w in ('a','b')})
        baseline=dict(**row,arms=arms)
        if a.split=='validation':require(baseline==expected[row['id']],'exact comparable historical baseline row')
        rows.append(dict(**row,arms=free,forced=forced));br.append(baseline)
        print(a.split,a.shard,row['id'],flush=True)
    require(model_hash(model)==info['state_sha256'] and model_hash(zero)==b['initial_adapter_sha256']
        and all(model_hash(v)==pins[k]['state_sha256'] for k,v in mat.items()),'all source and material unchanged')
    env=dict(cpu_model=next(l.split(':',1)[1].strip()
        for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
        profile=old.profile.PROFILE,capability=torch.backends.cpu.get_cpu_capability(),runner=os.environ.get('RUNNER_NAME'),
        config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest())
    return dict(contract=CONTRACT,status='COMPLETED',scope=SCOPE,split=a.split,shard=a.shard,
        source=info,cohort=b['cohort'],audit_sha256=sha(AUDIT),index_sha256=sha(INDEX),material=pins,
        environment=env,rows=rows,baseline_rows=br,source_and_material_unchanged=True,training_steps=0,
        matched_causal_interpretation_authorized=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)
def aggregate(a):
    g=gate();require(g is not None,'BLOCKED: descriptive activation required')
    import probe_phi_profile_matched_learning as old
    b=independent.baseline(a.baseline);review,_=g;pins=final_pins(review)
    names={f'{s}-{i}' for s in SPLITS for i in SHARDS}
    require({p.name for p in a.materials.iterdir()}==names,'all eight exact run/cold shards')
    results={};envs={}
    for split in SPLITS:
        rows=[];br=[];shards={}
        for i in SHARDS:
            folder=a.materials/f'{split}-{i}'
            require({p.name for p in folder.iterdir()}=={'report.json','cold.json'},'exact shard members')
            r=read(folder/'report.json');c=read(folder/'cold.json')
            require(c==dict(cold_exact=True,report_sha256=sha(folder/'report.json'),training_steps=0,actual=r),
                    'exact cold rerun and original report')
            require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['scope']==SCOPE
                and r['split']==split and r['shard']==i and r['source']==b['source'] and r['cohort']==b['cohort']
                and r['audit_sha256']==sha(AUDIT) and r['index_sha256']==sha(INDEX) and r['material']==pins
                and r['source_and_material_unchanged'] and r['training_steps']==0
                and all(r[k] is False for k in ('matched_causal_interpretation_authorized','semantic_gain_pass','assimilation_pass','admission')),
                'exact frozen shard scope')
            wanted=slice_shard(old.task.cohort(split),split,i)
            require(len(r['rows'])==len(r['baseline_rows'])==len(wanted),'complete fixed shard')
            for x,y,w in zip(r['rows'],r['baseline_rows'],wanted):
                require({k:v for k,v in x.items() if k not in ('arms','forced')}==w and
                    {k:v for k,v in y.items() if k!='arms'}==w
                    and set(x['arms'])==set(x['forced'])=={'base','zero',*KEYS}
                    and x['arms']['base']==x['arms']['zero'] and x['forced']['base']==x['forced']['zero']
                    and all(y['arms'][k]==x['arms'][k] for k in ('base','zero')),'exact row/source/zero binding')
                rows.append(x);br.append(y)
            shards[str(i)]=dict(report_sha256=sha(folder/'report.json'),cold_sha256=sha(folder/'cold.json'))
            envs[f'{split}-{i}']=r['environment']
        require([r['id'] for r in rows]==[x['id'] for x in old.task.cohort(split)],'complete original cohort')
        bs=old.previous.baseline_summary(br)
        if split=='validation':require(br==projected_validation(b) and bs==b['validation']['summary'],'exact baseline parity')
        results[split]=dict(baseline=bs,shards=shards,methods={})
        for m in METHODS:
            rr=[dict(r,arms={**{k:r['arms'][k] for k in ('base','zero')},**{k:r['arms'][m+'-'+k] for k in ARMS}},
                  forced={**{k:r['forced'][k] for k in ('base','zero')},**{k:r['forced'][m+'-'+k] for k in ARMS}}) for r in rows]
            s=old.previous.summary(rr);ls=old.likelihood_summary(rr)
            results[split]['methods'][m]=dict(summary=s,likelihood_summary=ls,
                observed_original_thresholds_met=old.previous.baseline_gate(bs) and old.previous.learned_gate(s))
    a.output.mkdir(parents=True,exist_ok=False)
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',scope=SCOPE,results=results,
        audit_sha256=sha(AUDIT),index_sha256=sha(INDEX),inference_environments=envs,
        training_profile_groups=review['recorded_profile_groups'],complete_shards=8,cold_exact=True,
        historical_gate_waived=False,matched_causal_interpretation_authorized=False,
        semantic_gain_pass=False,assimilation_pass=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','prepare','run','cold','aggregate'))
    p.add_argument('--split',choices=SPLITS);p.add_argument('--shard',type=int,choices=SHARDS)
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print('qualified='+str(gate() is not None).lower());return
    require(gate() is not None,'BLOCKED: separate descriptive evaluation not activated')
    if a.phase=='prepare':
        import probe_phi_profile_matched_learning as old
        old.prepare(a.baseline,a.transport);return
    if a.phase=='aggregate':aggregate(a);return
    require(a.split is not None and a.shard is not None and a.output is not None,'explicit fixed shard')
    r=evaluate(a)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'report.json',r)
    else:
        f=a.output/'report.json';exact=r==read(f)
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha(f),training_steps=0,actual=r))
        require(exact,'strict original cold equality')
if __name__=='__main__':main()
