"""ABA A3q: distinguish whole learned names from near-name extensions.

Frozen dev316/dev322/dev320 materials. New learned local boundary veto
compared with a matched span-only control. No native model training.
Never change an accepted address into a different known address.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,hidden,replacement,encode,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import parse
from probe_granite_contextual_memory import (PINS,PRIOR_PINS,NAMES,MAPPING,WORDS,TOTAL,OLD,
    load_frozen,verify_frozen)
from vibeweights.native_boundary_verifier import NativeBoundaryVerifier,candidate_features,compose_verified_memory

SEED=324;STEPS=240;WIDTH=32;BUDGET=12
MODES=('span','boundary');GRID=(-8.,-6.,-4.,-2.,-1.,0.,1.,2.,4.,6.,8.)
TEMPLATES={
 'train':('Give the assigned material of fictional stock item {name}, or unknown if it has no entry. One word.',
          'In the imagined materials ledger, what substance is recorded for {name}? Answer only copper, glass or unknown.',
          'Look up the material field for the invented object {name}. State the entry or unknown.'),
 'cal':('What is the material registered for fictional object {name}? If unlisted, use unknown. Only one word.',
        'Report the recorded substance of imaginary stock item {name}, or unknown if absent.'),
 'val':('Which material is listed for {name} in the made-up stock catalog? Give one word or unknown.',
        'For the fictional material record of {name}, return the listed material, or unknown if no record.'),
 'held':('Read the material associated with {name} in the invented stock registry. Reply unknown if absent.',
         'What substance is registered under imaginary item {name}? Answer only glass, copper or unknown.')}
# Synthetic near-name suffix/prefix families; distinct strings across splits.
VARIANTS={'train':('esh','tivo','Za:'),'cal':('uloq',),'val':('esin',),'held':('avex',)}
NEUTRAL={
 'held':('Repeat the name Mavilo.','Spell Bralvek.','Count the letters of fictional item Dunskar.',
         'What is glass used for?','Define a material catalog.','What is 49 minus 16?',
         'Translate leaf into French.','Return the word maple.')}
COHORT=hashlib.sha256(json.dumps([NAMES,MAPPING,TEMPLATES,VARIANTS,NEUTRAL,GRID],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def unknown_names(split):
    out=[]
    for i,name in enumerate(NAMES):
        for v in VARIANTS[split]:
            out.append(v[:-1]+name if v.endswith(':') else
                (v+name if split=='held' and i%2 else name+v))
    return out

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,
                category='old' if i<len(OLD) else 'new',labels={'a':WORDS[MAPPING[i]],'b':WORDS[1-MAPPING[i]]}))
    for i,name in enumerate(unknown_names(split)):
        for j,t in enumerate(TEMPLATES[split][:2]):
            rows.append(dict(id=f'unknown-{i}-{j}',prompt=t.format(name=name),slot=TOTAL,
                category='unknown',labels=None))
    rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=None,category='neutral',labels=None)
        for i,p in enumerate(NEUTRAL.get(split,())))
    return rows

@torch.no_grad()
def capture_rows(model,tok,rows,e):
    result=[]
    for r in rows:
        s=capture(model,encode(tok,r['prompt']),1)
        _,_,route,slot=e.address(s);candidates=[]
        for bank,offset in ((e.parent,0),(e.addition,e.parent.slots)):
            i,x,spans=candidate_features(bank,s)
            candidate=int(i[0])+offset
            candidates.append(dict(slot=candidate,span=list(spans[0]),features=x[0],
                correct=r['category'] in ('old','new') and candidate==r['slot']))
        result.append(dict(id=r['id'],category=r['category'],expected=r['slot'],
            original_route=int(route[0]),original_slot=int(slot[0]),candidates=candidates,
            state_sha256=tensor_hash(s)))
    return result

def fit(rows,dim,mode):
    torch.manual_seed(SEED);a=NativeBoundaryVerifier(dim,width=WIDTH,neighbors=mode=='boundary')
    initial=model_hash(a)
    opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001);rng=random.Random(SEED)
    groups=[[x['features'] for r in rows for x in r['candidates'] if x['correct']==k] for k in (True,False)]
    if not all(groups):raise RuntimeError('boundary practice labels')
    losses=[]
    for step in range(STEPS):
        x=torch.stack([rng.choice(g) for g in groups for _ in range(8)])
        y=torch.tensor([1.]*8+[0.]*8)
        opt.zero_grad(set_to_none=True);loss=F.binary_cross_entropy_with_logits(a(x),y)
        if not torch.isfinite(loss):raise RuntimeError('boundary loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%30==0 or step==STEPS-1:losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=STEPS,before=initial,after_uncalibrated=model_hash(a),
        candidate_counts=[len(g) for g in groups],losses=losses)

@torch.no_grad()
def raw(a,rows):
    return [dict(**{k:v for k,v in r.items() if k!='candidates'},
        candidates=[dict(**{k:v for k,v in x.items() if k!='features'},
                         score=float(a(x['features'][None,:])[0])) for x in r['candidates']]) for r in rows]

def assess(rows,t=None):
    result=[]
    for r in rows:
        route=r['original_route'];slot=r['original_slot']
        if route in (1,2) and t is not None:
            c=r['candidates'][route-1]
            if c['slot']!=slot:raise RuntimeError('candidate slot mismatch')
            if c['score']<t:route,slot=0,TOTAL
        k=r['category'];correct=route=={'old':1,'new':2,'unknown':0}[k] and slot==r['expected']
        result.append(dict(**r,route=route,slot=slot,correct=correct))
    summary={k:sum(r['correct'] for r in result if r['category']==k) for k in ('old','new','unknown')}
    summary['collisions']=sum(r['route']==3 for r in result)
    return result,summary

def calibrate(rows):
    candidates=[]
    for t in GRID:
        _,s=assess(rows,t)
        metric=s['old']/16+s['new']/8+s['unknown']/24
        candidates.append((metric,s['old']+s['new'],s['unknown'],t))
    return max(candidates)[-1]

def qualified(s):return s['old']>=14 and s['new']>=7 and s['unknown']>=20 and s['collisions']==0

def native(model,ids,*,e=None,unknown=None,verifier=None,prompt_len):
    if not 1<=prompt_len<=len(ids)<=256:raise RuntimeError('native budget')
    handles=[];state={};calls=[0,0]
    def source(m,a,o):
        calls[0]+=1;state['source']=hidden(o)[:,:prompt_len].detach()
    def target(m,a,o):
        calls[1]+=1;h=hidden(o)
        d,route,slot,relevant=compose_verified_memory(e,unknown,state['source'],h,prompt_len=prompt_len,verifier=verifier)
        state.update(route=int(route[0]),slot=int(slot[0]),relevant=bool(relevant[0]))
        return replacement(o,h+d)
    try:
        if e is not None:
            handles.append(model.model.layers[1].register_forward_hook(source))
            handles.append(model.model.layers[len(model.model.layers)-6].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.no_grad():scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if calls!=([1,1] if e is not None else [0,0]) or not torch.isfinite(scores).all():raise RuntimeError('native forward')
    return scores,{k:v for k,v in state.items() if k!='source'}

@torch.no_grad()
def generate(model,tok,r,e=None,unknown=None,verifier=None):
    ids=encode(tok,r['prompt']);tail=[];hashes=[];initial=None;_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores,d=native(model,ids+tail,e=e,unknown=unknown,verifier=verifier,prompt_len=len(ids))
        if initial is None:initial=d
        elif initial!=d:raise RuntimeError('decision drift')
        s=scores[-1];t=int(s.argmax());tail.append(t);hashes.append(tensor_hash(s))
        if t in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),logit_hashes=hashes,decision=initial)

def evaluate(model,tok,extensions,unknown,models):
    rows=[]
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r)}}
        for w,e in extensions.items():
            row['arms']['prior-'+w]=generate(model,tok,r,e,unknown)
            for mode,a in models.items():row['arms'][mode+'-'+w]=generate(model,tok,r,e,unknown,a)
        rows.append(row)
    return rows

def summarize(rows):
    result={}
    for arm in rows[0]['arms']:
        w='b' if arm.endswith('-b') else 'a';out={}
        for k in ('old','new','unknown','neutral'):
            group=[r for r in rows if r['category']==k]
            if k in ('old','new'):
                out[k+'_correct']=sum(r['arms'][arm]['parsed']==r['labels'][w] for r in group)
            elif k=='unknown':out['unknown_rendered']=sum(r['arms'][arm]['parsed']=='unknown' for r in group)
            else:out['neutral_logit_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in group)
            if arm=='base':continue
            def correct(r):
                d=r['arms'][arm]['decision']
                return not d['relevant'] if k=='neutral' else d['relevant'] and d['route']=={'old':1,'new':2,'unknown':0}[k] and d['slot']==r['slot']
            out[k+'_address']=sum(map(correct,group))
            if arm.startswith(('span-','boundary-')) and k in ('old','new'):
                out[k+'_prior_logit_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms']['prior-'+w]['logit_hashes'] for r in group)
        result[arm]=out
    return result

def run(folder,old_folder,growth_folder,unknown_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev324-local-boundary-verification-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},frozen_pins={k:list(v) for k,v in PINS.items()},
        materials={},training={},calibration={},validation={},admission=False,
        autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        names=[n for split in VARIANTS for n in unknown_names(split)]
        if len(set(names))!=len(names) or set(names)&set(NAMES):raise RuntimeError('name split')
        for name,path in [('world-a',old_folder),('world-b',old_folder),('new-a',growth_folder),('new-b',growth_folder),('domain',unknown_folder),('renderer',unknown_folder)]:
            p=name+'.safetensors';(folder/p).write_bytes((path/p).read_bytes())
        extensions,unknown=load_frozen(folder,dim)
        train,cal,val=[capture_rows(model,tok,cohort(split),extensions['a']) for split in ('train','cal','val')]
        models={}
        for mode in MODES:
            a,rec=fit(train,dim,mode);models[mode]=a;report['training'][mode]=rec
            rc=raw(a,cal);t=calibrate(rc);a.calibrate(t);cr,cs=assess(rc,t)
            vr,vs=assess(raw(a,val),t)
            report['calibration'][mode]=dict(rows=cr,summary=cs,threshold=t)
            report['validation'][mode]=dict(rows=vr,summary=vs,qualified=qualified(vs))
            p=folder/(mode+'.safetensors');save_file(a.state_dict(),str(p))
            report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a))
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],frozen_pins=report['frozen_pins'],
            materials=report['materials'],training=report['training'],calibration=report['calibration'],validation=report['validation']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        ha=capture_rows(model,tok,[r for r in cohort('held') if r['category']!='neutral'],extensions['a'])
        hr={mode:dict(zip(('rows','summary'),assess(raw(a,ha),float(a.threshold)))) for mode,a in models.items()}
        hr['prior']=dict(zip(('rows','summary'),assess(raw(models['boundary'],ha))))
        rows=evaluate(model,tok,extensions,unknown,models);s=summarize(rows)
        unchanged=model_hash(model)==start and verify_frozen(extensions,unknown) and all(model_hash(a)==report['materials'][m]['state'] for m,a in models.items())
        # Address-only calibration is independent of the frozen domain gate.
        # Full generation also tests actual decisions under domain relevance.
        gate=report['validation']['boundary']['qualified'] and qualified(hr['boundary']['summary'])
        full=all(s['boundary-'+w]['old_address']>=14 and s['boundary-'+w]['new_address']>=7
            and s['boundary-'+w]['unknown_address']>=20 and s['boundary-'+w]['neutral_address']==8 for w in extensions)
        advantage=hr['boundary']['summary']['unknown']>=max(hr['prior']['summary']['unknown'],hr['span']['summary']['unknown'])+3
        retention=all(s['boundary-'+w]['old_prior_logit_exact']==16 and s['boundary-'+w]['new_prior_logit_exact']==8
            and s['boundary-'+w]['neutral_logit_exact']==8 for w in extensions)
        report.update(status='COMPLETED',held_address=hr,rows=rows,summary=s,
            source_and_frozen_unchanged=unchanged,boundary_address_gate=gate,actual_domain_address_gate=full,
            boundary_advantage_gate=advantage,exact_known_retention_gate=retention,
            bounded_boundary_gate=unchanged and gate and full and advantage and retention)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    extensions,unknown=load_frozen(folder,r['hidden_size']);models={}
    for mode,pin in r['materials'].items():
        p=folder/(mode+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeBoundaryVerifier(r['hidden_size'],width=WIDTH,neighbors=mode=='boundary')
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        models[mode]=a
    ha=capture_rows(model,tok,[r for r in cohort('held') if r['category']!='neutral'],extensions['a'])
    hr={mode:dict(zip(('rows','summary'),assess(raw(a,ha),float(a.threshold)))) for mode,a in models.items()}
    hr['prior']=dict(zip(('rows','summary'),assess(raw(models['boundary'],ha))))
    rows=evaluate(model,tok,extensions,unknown,models)
    exact=rows==r['rows'] and hr==r['held_address'] and model_hash(model)==SOURCE and verify_frozen(extensions,unknown)
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_address=hr,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True)
    for name in ('old','growth','unknown'):p.add_argument('--'+name,type=Path)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if any(x is None for x in (a.old,a.growth,a.unknown)):raise RuntimeError('frozen materials required')
        run(a.output,a.old,a.growth,a.unknown)
    else:cold(a.output)
if __name__=='__main__':main()
