"""ABA A3o: independently trained append-only local association block.

Exact dev316 old keys and values frozen. New block is trained to reject
old names and unknowns. No runtime labels, old/new host selection or lookup.
Local conflicts abstain. No domain/unknown renderer or correction in this
isolated growth test; old known output retention is measured against parent.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,hidden,replacement,encode,eos_id,model_hash,tensor_hash,sha_file,dump,generate as prior_generate)
from probe_granite_counterfactual_knowledge import parse,answer_ids
from probe_granite_contrastive_span import NAMES as OLD,BITS as OLD_BITS,WORDS
from probe_granite_unknown_rendering import PRIOR_PINS,load_priors
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.local_association_extension import LocalAssociationExtension

NEW=('Bralvek','Jomira','Dunskar','Veltuni');BITS=(1,0,0,1)
UNKNOWN={'train':('Bralven','Jomiro','Dunsker','Veltuna','Bravek','Jomera','Dunsar','Veluni'),
    'cal':('Bralvik','Jomirak','Dunskor','Veltuno'),
    'val':('Bralvok','Jomiru','Dunskarv','Veltunik'),
    'held':('Bralvex','Jomirat','Dunskarn','Veltunir')}
TEMPLATES={
 'train':('In the invented stock ledger, give the recorded material of {name}. Answer copper, glass or unknown.',
          'Which substance is listed for fictional entry {name}? Only the material or unknown.',
          'For imaginary item {name}, give its registered material. Reply with one word.',
          'Return the material field of made-up object {name}, or unknown if no record exists.'),
 'cal':('What material is assigned to {name} in the imagined inventory? If absent say unknown.',
        'Give the substance recorded for fictional catalog entry {name}. Only one word.'),
 'val':('Which material does the imaginary stock ledger list under {name}? Use unknown if unlisted.',
        'For the invented record named {name}, answer with its listed substance or unknown.'),
 'held':('State the material registered for {name} in the fictional stock ledger, or unknown if absent.',
         'Read the material entry of imaginary object {name}. Return copper, glass or unknown.')}
NEUTRAL={
 'train':('Return the word amber.','What is 37 minus 11?','Translate door into French.','Name a common bird.'),
 'cal':('Return the word frost.','What is 34 minus 9?','Translate sky into Spanish.','Name a common tree.'),
 'val':('Return the word moss.','What is 42 minus 13?','Translate grass into German.','Name a common fish.'),
 'held':('Return only the word cedar.','What is 38 minus 7?','Translate stone into Spanish.','Name a common vegetable.')}
SEED=322;KEY_STEPS=180;VALUE_STEPS=64;BUDGET=12;WIDTH=64;SPAN=8
O=len(OLD);N=len(NEW);TOTAL=O+N
THRESHOLDS=(-8.,-6.,-4.,-2.,0.,1.,2.,3.,4.,6.,8.,12.,16.)
MARGINS=(0.,.25,.5,1.,2.,3.,4.,6.)
COHORT=hashlib.sha256(json.dumps([OLD,OLD_BITS,NEW,BITS,UNKNOWN,TEMPLATES,NEUTRAL,THRESHOLDS,MARGINS],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(split):
    rows=[];ts=TEMPLATES[split]
    for category,names,bits,offset in (('old',OLD,OLD_BITS,0),('new',NEW,BITS,O)):
        for i,name in enumerate(names):
            for j,t in enumerate(ts if category=='new' else ts[:2]):
                rows.append(dict(id=f'{category}-{i}-{j}',template=j,category=category,
                    prompt=t.format(name=name),slot=offset+i,labels={'a':WORDS[bits[i]],'b':WORDS[1-bits[i]]}))
    for i,name in enumerate(UNKNOWN[split]):
        for j,t in enumerate(ts[:2]):
            rows.append(dict(id=f'unknown-{i}-{j}',template=j,category='unknown',prompt=t.format(name=name),
                slot=TOTAL,labels=None))
    rows.extend(dict(id=f'neutral-{i}',template=None,category='neutral',prompt=p,slot=TOTAL,labels=None)
        for i,p in enumerate(NEUTRAL[split]))
    return rows

def fresh(dim):return NativeSpanAssociation(dim,N,width=WIDTH,max_span=SPAN,max_fraction=.25)

def practice_spans(tok,rows):
    result={}
    for j in range(len(TEMPLATES['train'])):
        rs=[r for r in rows if r['template']==j];seq=[encode(tok,r['prompt']) for r in rs]
        n=min(map(len,seq));lo=0;tail=0
        while lo<n and len({s[lo] for s in seq})==1:lo+=1
        while tail<n-lo and len({s[-1-tail] for s in seq})==1:tail+=1
        for r,ids in zip(rs,seq):
            if r['category']!='new':continue
            hi=len(ids)-tail
            if not 1<=hi-lo<=SPAN:raise RuntimeError('span bound')
            result[r['id']]=(lo,hi)
    if len(result)!=16:raise RuntimeError('practice spans')
    return result

@torch.no_grad()
def capture_rows(model,tok,rows,prior):
    out=[]
    for r in rows:
        s=capture(model,encode(tok,r['prompt']),1)
        p=prior.scores(s).softmax(-1)[0]
        out.append({**r,'state':s,'old_posterior':p.tolist(),'old_slot':int(p.argmax()),
            'state_sha256':tensor_hash(s)})
    return out

def fit_keys(rows,spans,dim):
    torch.manual_seed(SEED);a=fresh(dim);initial=model_hash(a)
    opt=torch.optim.AdamW([a.keys,a.bias,*a.project.parameters()],lr=.001,weight_decay=.001)
    rng=random.Random(SEED);losses=[]
    groups=[[r for r in rows if r['slot']==O+i] for i in range(N)]
    # Balance negative types, not just the dominant old-name group.
    negatives=[[r for r in rows if r['category']==k] for k in ('old','unknown','neutral')]
    for step in range(KEY_STEPS):
        selected=[rng.choice(g) for g in groups]
        neg=[rng.choice(g) for g in negatives]
        opt.zero_grad(set_to_none=True)
        pos=torch.stack([a.practice_loss(r['state'],r['slot']-O,spans[r['id']]) for r in selected]).mean()
        loss=pos+torch.stack([a.practice_loss(r['state'],N) for r in neg]).mean()
        if not torch.isfinite(loss):raise RuntimeError('key loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%30==0 or step==KEY_STEPS-1:losses.append(float(loss.detach()))
    return a.freeze_keys().eval(),dict(steps=KEY_STEPS,before=initial,after_uncalibrated=model_hash(a),losses=losses)

@torch.no_grad()
def raw(a,rows):
    return [{**{k:v for k,v in r.items() if k!='state'},
        'new_scores':a.known_scores(r['state'])[0].tolist()} for r in rows]

def assess(rows,t,m):
    out=[]
    for r in rows:
        s=torch.tensor(r['new_scores'],dtype=torch.float32)
        i,j=sorted(range(N),key=lambda k:(-float(s[k]),k))[:2]
        u=torch.maximum(torch.tensor(t,dtype=torch.float32),s[j]+m)+1e-6
        new=i if s[i]>=u else N;old=r['old_slot'];route=int(old!=O)+2*int(new!=N)
        slot=old if route==1 else O+new if route==2 else TOTAL
        out.append(dict(**r,new_slot=new,route=route,predicted=slot))
    summary={}
    for k in ('old','new','unknown','neutral'):
        rs=[r for r in out if r['category']==k]
        # Unknown/neutral success requires BOTH abstaining, not a conflict.
        expected={'old':1,'new':2,'unknown':0,'neutral':0}[k]
        summary[k+'_total']=len(rs);summary[k+'_correct']=sum(r['predicted']==r['slot'] and r['route']==expected for r in rs)
    summary['conflicts']=sum(r['route']==3 for r in out)
    return out,summary

def calibrate(rows):
    candidates=[]
    for t in THRESHOLDS:
        for m in MARGINS:
            _,s=assess(rows,t,m)
            score=sum(s[k+'_correct']/s[k+'_total'] for k in ('old','new','unknown','neutral'))
            candidates.append((score,s['old_correct'],-s['conflicts'],s['new_correct'],t,m))
    return max(candidates)[-2:]

def qualified(s):
    return s['old_correct']>=14 and s['new_correct']>=7 and s['unknown_correct']>=6 and s['neutral_correct']>=3 and s['conflicts']<=1

@torch.no_grad()
def checked(parent,a,rows,t,m):
    rr,s=assess(raw(a,rows),t,m);e=LocalAssociationExtension(parent,a)
    for row,item in zip(rr,rows):
        _,_,route,slot=e.address(item['state'])
        if (int(route[0]),int(slot[0]))!=(row['route'],row['predicted']):raise RuntimeError('decision mismatch')
    return rr,s

def native(model,ids,*,extension,prompt_len,grad=False):
    if not 1<=prompt_len<=len(ids)<=256:raise RuntimeError('native budget')
    state={};handles=[];calls=[0,0]
    def source(m,a,o):
        calls[0]+=1;state['s']=hidden(o)[:,:prompt_len].detach()
    def target(m,a,o):
        calls[1]+=1;h=hidden(o)
        d,route,slot=extension.residual(state['s'],h,first_position=prompt_len-1)
        state.update(route=int(route[0]),slot=int(slot[0]))
        return replacement(o,h+d)
    try:
        if extension is not None:
            handles.append(model.model.layers[1].register_forward_hook(source))
            handles.append(model.model.layers[len(model.model.layers)-6].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if calls!=([1,1] if extension is not None else [0,0]) or not torch.isfinite(scores).all():raise RuntimeError('native forward')
    return scores,state

def fit_values(model,tok,parent,keys,rows,world,dim):
    a=fresh(dim);a.load_state_dict(keys.state_dict(),strict=True);a.freeze_keys().eval()
    e=LocalAssociationExtension(parent,a);start=model_hash(a)
    opt=torch.optim.AdamW([a.values],lr=.02,weight_decay=.001);rng=random.Random(SEED);losses=[]
    data=[(encode(tok,r['prompt']),r['slot'],answer_ids(tok,r['labels'][world])) for r in rows]
    order=list(range(len(data)));rng.shuffle(order);eos,_=eos_id(model)
    for step in range(VALUE_STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,slot,ans=data[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        s,state=native(model,ids+ans,extension=e,prompt_len=len(ids),grad=True)
        if state['route']!=2 or state['slot']!=slot:raise RuntimeError('practice address drift')
        loss=F.cross_entropy(s[len(ids)-1:],torch.tensor(ans+[eos],dtype=torch.long))
        if not torch.isfinite(loss):raise RuntimeError('value loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()) or any(p.grad is not None for p in parent.parameters()):raise RuntimeError('frozen gradient leak')
        if a.values.grad is None or not torch.isfinite(a.values.grad).all():raise RuntimeError('value gradient')
        torch.nn.utils.clip_grad_norm_([a.values],1.);opt.step()
        if step%8==0 or step==VALUE_STEPS-1:losses.append(float(loss.detach()))
    a.eval().requires_grad_(False)
    for k,v in keys.state_dict().items():
        if k!='values' and not torch.equal(v,a.state_dict()[k]):raise RuntimeError('key mutation')
    return a,dict(steps=VALUE_STEPS,before=start,after=model_hash(a),losses=losses)

@torch.no_grad()
def generate(model,tok,row,e):
    ids=encode(tok,row['prompt']);tail=[];hashes=[];initial=None;_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores,state=native(model,ids+tail,extension=e,prompt_len=len(ids))
        d=(state.get('route'),state.get('slot'))
        if initial is None:initial=d
        elif initial!=d:raise RuntimeError('address drift')
        s=scores[-1];t=int(s.argmax());tail.append(t);hashes.append(tensor_hash(s))
        if t in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),logit_hashes=hashes,route=initial[0],slot=initial[1])

def evaluate(model,tok,priors,additions):
    rows=[];extensions={w:LocalAssociationExtension(priors[w],a) for w,a in additions.items()}
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r,None)}}
        for w,a in priors.items():row['arms']['prior-'+w]=prior_generate(model,tok,r,a,1)
        for w,e in extensions.items():row['arms']['grown-'+w]=generate(model,tok,r,e)
        rows.append(row)
    return rows

def summarize(rows):
    out={}
    for arm in rows[0]['arms']:
        w='b' if arm.endswith('-b') else 'a';s={}
        for k in ('old','new'):
            group=[r for r in rows if r['category']==k]
            s[k+'_correct']=sum(r['arms'][arm]['parsed']==r['labels'][w] for r in group)
            s[k+'_both']=sum(all(r['arms'][arm]['parsed']==r['labels'][w] for r in group[i:i+2]) for i in range(0,len(group),2))
        if arm.startswith('grown-'):
            for k in ('old','unknown','neutral'):
                s[k+'_prior_logit_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms']['prior-'+w]['logit_hashes']
                    for r in rows if r['category']==k)
        out[arm]=s
    flips=sum(r['arms']['grown-a']['parsed']==r['labels']['a'] and r['arms']['grown-b']['parsed']==r['labels']['b']
        for r in rows if r['category']=='new') if 'grown-a' in out else 0
    return out,flips

def save(folder,name,a,report):
    p=folder/(name+'.safetensors');save_file(a.state_dict(),str(p))
    report['materials'][name]=dict(file=sha_file(p),state=model_hash(a))

def run(folder,prior_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev322-additive-local-association-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},materials={},value_training={},
        admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        priors=load_priors(prior_folder,dim)
        for w in priors:(folder/('world-'+w+'.safetensors')).write_bytes((prior_folder/('world-'+w+'.safetensors')).read_bytes())
        train=cohort('train');captured=capture_rows(model,tok,train,priors['a'])
        spans=practice_spans(tok,train);keys,rec=fit_keys(captured,spans,dim);report['key_training']=rec
        cal=capture_rows(model,tok,cohort('cal'),priors['a'])
        t,m=calibrate(raw(keys,cal));keys.calibrate(t,m);cr,cs=checked(priors['a'],keys,cal,t,m)
        vr,vs=checked(priors['a'],keys,capture_rows(model,tok,cohort('val'),priors['a']),t,m)
        tr,ts=checked(priors['a'],keys,captured,t,m)
        eligible=[r for r,a in zip(train,tr) if r['category']=='new' and a['route']==2 and a['predicted']==r['slot']]
        counts=[sum(r['slot']==O+i for r in eligible) for i in range(N)]
        ready=qualified(vs) and min(counts)>=3
        report.update(calibration=dict(rows=cr,summary=cs,threshold=t,margin=m),
            validation=dict(rows=vr,summary=vs,qualified=qualified(vs)),practice_spans=spans,eligible_per_new_slot=counts)
        save(folder,'new-keys',keys,report)
        additions={}
        if ready:
            for w in priors:
                a,rec=fit_values(model,tok,priors[w],keys,eligible,w,dim);additions[w]=a
                report['value_training'][w]=rec;save(folder,'new-'+w,a,report)
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],prior_pins=report['prior_pins'],
            calibration=report['calibration'],validation=report['validation'],eligible_per_new_slot=counts,value_training=report['value_training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        hr,hs=checked(priors['a'],keys,capture_rows(model,tok,cohort('held'),priors['a']),t,m)
        rows=evaluate(model,tok,priors,additions);s,flips=summarize(rows)
        unchanged=model_hash(model)==start and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items()) and model_hash(keys)==report['materials']['new-keys']['state'] and all(model_hash(a)==report['materials']['new-'+w]['state'] for w,a in additions.items())
        address=ready and qualified(hs)
        gain=ready and all(s['grown-'+w]['new_correct']>=6 and s['grown-'+w]['new_both']>=3 and s['grown-'+w]['new_correct']>=s['prior-'+w]['new_correct']+2 for w in priors) and flips>=5
        retention=ready and all(s['grown-'+w]['old_prior_logit_exact']==16 and s['grown-'+w]['unknown_prior_logit_exact']==8 and s['grown-'+w]['neutral_prior_logit_exact']==4 for w in priors)
        report.update(status='COMPLETED',held_address=dict(rows=hr,summary=hs),rows=rows,summary=s,
            correct_new_counterfactual_flips=flips,source_and_priors_unchanged=unchanged,
            additive_address_gate=address,new_recall_gate=gain,exact_parent_retention_gate=retention,
            bounded_additive_growth_gate=unchanged and address and gain and retention)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    priors=load_priors(folder,r['hidden_size']);loaded={}
    for name,pin in r['materials'].items():
        p=folder/(name+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=fresh(r['hidden_size']);a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        loaded[name]=a
    keys=loaded['new-keys'];hr,hs=checked(priors['a'],keys,capture_rows(model,tok,cohort('held'),priors['a']),float(keys.threshold),float(keys.margin))
    rows=evaluate(model,tok,priors,{w:loaded['new-'+w] for w in priors if 'new-'+w in loaded})
    exact=rows==r['rows'] and dict(rows=hr,summary=hs)==r['held_address'] and model_hash(model)==SOURCE and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items())
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_address=dict(rows=hr,summary=hs),training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
