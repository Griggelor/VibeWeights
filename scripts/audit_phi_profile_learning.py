"""Independent offline audit of dev392 original ZIPs, not a model or training runner."""
import argparse
import hashlib
import json
import math
import random
import re
import zipfile
from pathlib import Path
import probe_phi_format_bound_semantic_baseline as task

CONTRACT='dev397-independent-profile-learning-audit-v1'
RUN=48810880780
ACTIVE_MANIFEST_BLOB='f2219794e8f347d7766bcb1de9e4f3627fb66eb2'
BASELINE_SHA='1a66b62d6a79c0891b8e22774bbb0e16b34d20beae9133c5e3da5078eec21dff'
TRAIN_CONTRACT='dev392-phi-profile-matched-learning-v1'
METHODS=('ce','contrastive')
ARMS=('a','b','a-control','b-control')
ALL=('base','zero',*ARMS)
SPLITS=('validation','held')
def require(x,msg):
    if not x:raise RuntimeError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def hexhash(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def gitblob(x):return hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()
def close(a,b):
    # Floating receipt arithmetic only; never used for material parity or a scientific gate.
    return math.isclose(a,b,rel_tol=2e-6,abs_tol=2e-6)

def unpack(path,names):
    data=path.read_bytes()
    with zipfile.ZipFile(path) as z:
        ns=z.namelist()
        require(len(ns)==len(set(ns)) and set(ns)==set(names) and z.testzip() is None,'exact ZIP members/CRC: '+path.name)
        files={n:z.read(n) for n in ns}
    return files,dict(zip_sha256=sha(data),size=len(data),members={n:dict(sha256=sha(v),size=len(v)) for n,v in sorted(files.items())})

def state_hash(raw):
    import torch
    from safetensors.torch import load
    tensors=load(raw);h=hashlib.sha256()
    for name,v in sorted(tensors.items()):
        a=v.detach().contiguous().cpu()
        require(bool(torch.isfinite(a).all()),'nonfinite saved state')
        t=hashlib.sha256(str(a.dtype).encode()+json.dumps(list(a.shape)).encode()+a.reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()
        h.update(name.encode()+b'\0'+t.encode()+b'\0')
    return h.hexdigest(),{k:list(v.shape) for k,v in sorted(tensors.items())}

def schedule():
    rows=task.cohort('practice');rng=random.Random(task.SEED);out=[]
    for epoch in range(task.EPOCHS):
        order=list(range(len(rows)));rng.shuffle(order)
        out.extend((epoch,rows[i]) for i in order)
    require(len(out)==32,'fixed schedule')
    return out

def correct(o,w):
    return o['terminated'] is True and re.fullmatch(re.escape(w)+r'[.!]?',' '.join(o['text'].strip().casefold().split())) is not None

def summary(rows,explicit=False):
    key='explicit_paired' if explicit else 'paired'
    s=dict(rule=0,text=0,text_retained=0,zero_exact=True,families={});s[key]=0
    if not explicit:s.update(control_paired=0,base_paired=0)
    for r in rows:
        a=r['arms'];labels=r['labels']
        s['zero_exact'] &= a['base']==a['zero']
        if r['kind']=='text':
            s['text']+=1;s['text_retained']+=int(all(correct(a[k],labels['a']) for k in (('base',) if explicit else ('base','a','b'))));continue
        ok=all(correct(a[('explicit-' if explicit else '')+w],labels[w]) for w in ('a','b'))
        s['rule']+=1;s[key]+=int(ok)
        f=s['families'].setdefault(str(r['family']),[0,0]);f[0]+=int(ok);f[1]+=1
        if not explicit:
            s['control_paired']+=int(all(correct(a[w+'-control'],labels[w]) for w in ('a','b')))
            s['base_paired']+=int(all(correct(a['base'],labels[w]) for w in ('a','b')))
    return s

def gate(s,explicit=False):
    key='explicit_paired' if explicit else 'paired'
    return (s['zero_exact'] and s['rule']>0 and s['text']>0 and s[key]>=.875*s['rule']
        and s['text_retained']==s['text'] and all(a>=.75*b for a,b in s['families'].values())
        and (explicit or s['paired']-s['control_paired']>=.25*s['rule']))

def likelihood(rows):
    rr=[r for r in rows if r['kind']=='rule']
    def pair(r,suffix):
        return all(r['forced'][w+suffix][r['labels'][w]]['logp']>
            r['forced'][w+suffix][r['labels']['b' if w=='a' else 'a']]['logp'] for w in ('a','b'))
    return dict(rule=len(rr),true_paired=sum(pair(r,'') for r in rr),corrupt_paired=sum(pair(r,'-control') for r in rr))

def audit_step(s,epoch,row,arm,method,last,target_tokens):
    pos=row['controls' if arm.endswith('-control') else 'labels'][arm[0]]
    neg=next(w for w in task.WORDS if w!=pos)
    q=s['receipt']
    require(s['row']==row['id'] and s['epoch']==epoch and s['positive']==pos and s['negative']==neg
        and s['target_tokens']==target_tokens[pos] and s['wrong_tokens']==target_tokens[neg]
        and s['before']==last and hexhash(s['after']) and s['after']!=last
        and q['steps']==1 and q['source_parameters_updated']==0 and q['target_tokens']==len(target_tokens[pos]),
        'exact schedule/label/hash chain')
    require(all(math.isfinite(q[k]) for k in ('loss_before','loss_after','gradient_norm','clip_scale'))
        and q['gradient_norm']>0 and close(q['clip_scale'],min(1.,task.CLIP/q['gradient_norm'])),
        'finite local update/clip receipt')
    if method=='contrastive':
        require(q['serial_gradient_passes']==2 and q['native_forward_passes']==5
            and q['gradient_weighting']=='native-output-before-backward'
            and q['negative_target_tokens']==len(target_tokens[neg])
            and q['contrast_weight']==task.CONTRAST_WEIGHT and q['margin']==task.MARGIN,'contrastive receipt contract')
        for side in ('before','after'):
            a=q['positive_ce_'+side];b=q['negative_ce_'+side];x=task.MARGIN+a-b
            obj=a+task.CONTRAST_WEIGHT*(max(x,0.)+math.log1p(math.exp(-abs(x))))
            require(close(q['loss_'+side],obj) and close(q['preference_margin_'+side],b-a),'contrastive objective receipt arithmetic')
        x=task.MARGIN+q['positive_ce_before']-q['negative_ce_before']
        w=task.CONTRAST_WEIGHT*(1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x)))
        require(close(q['contrast_coefficient'],w),'contrastive coefficient')
    return s['after']

def audit_train(path,b,pin,method,arm):
    fs,archive=unpack(path,('progress.json','preheld.json','adapter.safetensors'))
    r=json.loads(fs['preheld.json']);pr=json.loads(fs['progress.json'])
    require(r['contract']==TRAIN_CONTRACT and r['status']=='COMPLETED' and r['cohort']==task.COHORT
        and r['method']==method and r['arm']==arm and r['prerequisites_sha256']==pin and r['source']==b['source']
        and r['source_unchanged'] and not r['held_model_read'] and not r['admission']
        and r['initial_adapter_sha256']==b['initial_adapter_sha256'] and r['training_steps']==32
        and pr['steps']==r['steps'] and pr['training_steps']==32
        and r['file_sha256']==sha(fs['adapter.safetensors']),'complete frozen training receipt')
    wanted=schedule();require(len(r['steps'])==len(wanted),'all update receipts')
    last=r['initial_adapter_sha256']
    for s,(epoch,row) in zip(r['steps'],wanted):last=audit_step(s,epoch,row,arm,method,last,b['target_tokens'])
    h,shapes=state_hash(fs['adapter.safetensors'])
    require(last==r['state_sha256']==h,'final actual adapter state hash')
    return dict(preheld_sha256=sha(fs['preheld.json']),file_sha256=r['file_sha256'],state_sha256=h),dict(archive=archive,
        steps=32,shapes=shapes,initial=r['initial_adapter_sha256'],
        loss_before_first=r['steps'][0]['receipt']['loss_before'],loss_after_last=r['steps'][-1]['receipt']['loss_after'])

def check_generation(o,eos):
    require(set(o)=={'input_tokens','tokens','text','terminated','processed_tokens'}
        and bool(o['tokens']) and bool(o['input_tokens']) and len(o['tokens'])<=16
        and o['terminated']==(o['tokens'][-1] in eos)
        and o['processed_tokens']==sum(len(o['input_tokens'])+j for j in range(len(o['tokens']))),'free native generation receipt')

def audit_eval(final,pre,b,pin,method,split,materials):
    fs,archive=unpack(final,('report.json','cold.json'));ps,prearchive=unpack(pre,('report.json',))
    require(fs['report.json']==ps['report.json'],'unchanged pre-cold report bytes')
    r=json.loads(fs['report.json']);c=json.loads(fs['cold.json'])
    require(c['cold_exact'] and c['training_steps']==0 and c['actual']==r and c['report_sha256']==sha(fs['report.json'])
        and r['contract']==TRAIN_CONTRACT and r['status']=='COMPLETED' and r['method']==method and r['split']==split
        and r['cohort']==task.COHORT and r['source']==b['source'] and r['prerequisites_sha256']==pin
        and r['preheld']==materials and r['source_and_material_unchanged'] and r['training_steps']==0
        and not r['semantic_gain_pass'] and not r['assimilation_pass'] and not r['admission'],'exact frozen evaluation/cold receipt')
    rows=r['rows'];br=r['baseline']['rows'];want=task.cohort(split)
    require(len(rows)==len(br)==len(want),'complete fixed evaluation cohort')
    counts=0;forced_targets=0
    for row,base,w in zip(rows,br,want):
        require({k:v for k,v in row.items() if k not in ('arms','forced')}==w
            and {k:v for k,v in base.items() if k!='arms'}==w
            and set(row['arms'])==set(row['forced'])==set(ALL)
            and set(base['arms'])==({'base','zero','explicit-a','explicit-b'} if w['kind']=='rule' else {'base','zero'})
            and row['arms']['base']==row['arms']['zero']
            and row['forced']['base']==row['forced']['zero']
            and all(base['arms'][k]==row['arms'][k] for k in ('base','zero')),'exact row/source/zero binding')
        for o in (*row['arms'].values(),*base['arms'].values()):check_generation(o,b['source']['eos'])
        counts+=len(row['arms'])+len(base['arms'])-2
        if w['kind']=='rule':
            for a,f in row['forced'].items():
                require(set(f)==set(task.WORDS),'both forced continuations')
                for target,v in f.items():
                    require(v['tokens']==b['target_tokens'][target] and len(v['steps'])==len(v['tokens'])
                        and all(math.isfinite(q['logp']) and q['logp']<=0 and q['rank']>=1
                            and math.isfinite(q['margin']) and q['margin']<=0 and math.isfinite(q['logit']) for q in v['steps'])
                        and v['logp']==sum(q['logp'] for q in v['steps']),'exact forced score arithmetic')
                    forced_targets+=1
        else:require(all(f is None for f in row['forced'].values()),'no forced neutral scoring')
    ss=summary(rows);bs=summary(br,True);ls=likelihood(rows)
    require(ss==r['summary'] and bs==r['baseline']['summary'] and ls==r['likelihood_summary']
        and r['bounded_split_free_gate']==(gate(ss) and gate(bs,True)),'independent summary and unchanged scientific gate')
    if split=='validation':require(r['baseline']==b['validation'],'exact baseline validation rows')
    return dict(archive=archive,prearchive=prearchive,free_calls=counts,forced_targets=forced_targets,
        summary=ss,baseline=bs,likelihood=ls,bounded_split_free_gate=r['bounded_split_free_gate'])

def audit(folder,baseline,manifest,out,training_only=False):
    raw=manifest.read_bytes();require(gitblob(raw)==ACTIVE_MANIFEST_BLOB,'exact activated manifest copy')
    pin=sha(raw);m=json.loads(raw)
    require(m['qualified'] and not m['historical']['dev376_activated'],'separate active profile')
    bs,bza=unpack(baseline,('report.json','backend.json'))
    require(sha(bs['report.json'])==BASELINE_SHA,'exact audited baseline profile')
    b=json.loads(bs['report.json'])['baseline']
    require(b['cohort']==task.COHORT and b['positive_control_gate'] and not b['held_model_read'],'exact positive baseline')
    expected={f'trained-{x}-{a}.zip' for x in METHODS for a in ARMS}
    if not training_only:expected|={f'matched-{x}-{s}{suffix}.zip' for x in METHODS for s in SPLITS for suffix in ('','-pre-cold')}
    require(set(p.name for p in folder.iterdir())==expected,'explicit complete ZIP set, no cherry picking')
    material={};training={};evaluation={}
    for method in METHODS:
        material[method]={};training[method]={}
        for arm in ARMS:
            material[method][arm],training[method][arm]=audit_train(folder/f'trained-{method}-{arm}.zip',b,pin,method,arm)
        require(len({v['state_sha256'] for v in material[method].values()})==4,'distinct frozen arms')
        if not training_only:
            evaluation[method]={s:audit_eval(folder/f'matched-{method}-{s}.zip',folder/f'matched-{method}-{s}-pre-cold.zip',
                b,pin,method,s,material[method]) for s in SPLITS}
    result=dict(contract=CONTRACT,status='COMPLETED',run=RUN,active_manifest_sha256=pin,baseline=bza,
        actual_training_receipts=256,material=material,training=training,evaluation=evaluation,
        training_only=training_only,complete_evaluation=not training_only,
        model_executed=False,historical_gate_waived=False,admission=False)
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')

def main():
    p=argparse.ArgumentParser()
    for k in ('folder','baseline','manifest','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--training-only',action='store_true')
    a=p.parse_args();audit(a.folder,a.baseline,a.manifest,a.output,a.training_only)
if __name__=='__main__':main()
