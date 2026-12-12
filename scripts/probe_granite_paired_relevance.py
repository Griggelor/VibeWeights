"""ABA A3r: paired intent relevance with frozen cumulative local memory.

Only the domain gate is trained. Compare exact old gate, warm continuation,
and fresh same architecture. No boundary verifier, no learned slot changes.
Pair relevant and irrelevant instructions with the SAME name and domain words.
Fresh disjoint instruction templates and unknown names; no held adaptation.
"""
import argparse,hashlib,json,random,copy
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,encode,model_hash,tensor_hash,sha_file,dump)
from probe_granite_contextual_memory import (PINS,PRIOR_PINS,NAMES,MAPPING,WORDS,TOTAL,OLD,
    load_frozen,verify_frozen,generate)
from vibeweights.native_unknown_renderer import NativeDomainGate
from vibeweights.native_domain_candidate import bind_domain_candidate

SEED=325;STEPS=160;WIDTH=32
MODES=('warm','fresh');GRID=(-12.,-8.,-6.,-4.,-3.,-2.,-1.,0.,1.,2.,3.,4.,6.,8.,12.)
# Each pair contains a lookup request and a contrasting request with similar vocabulary.
PAIRS={
 'train':(
 ('From the imagined item register, retrieve the material of {name}. Give the entry or unknown.',
  'In the imagined item register, count the letters in the name {name}; do not retrieve its material.'),
 ('What is the substance recorded for {name} in the made-up inventory? Answer with the field value.',
  'In the made-up inventory phrase "substance recorded for {name}", repeat only the item name.'),
 ('Tell me the registered material for fictional object {name}, or say unknown if it is missing.',
  'Translate into German: "the registered material for fictional object {name}". Do not answer it.')),
 'cal':(
 ('Identify the stored material of imaginary entry {name}. Return its substance or unknown.',
  'For imaginary entry {name}, spell its name, not its stored material.'),
 ('Read the material field of made-up stock item {name}, if present. One word or unknown.',
  'Copy the phrase "material field of made-up stock item {name}" exactly.')),
 'val':(
 ('Which substance does the invented inventory assign to {name}? Supply the entry or unknown.',
  'In the invented inventory, give the length of the name {name}, rather than its assigned substance.'),
 ('Report the material associated with fictional record {name}, or unknown if unlisted.',
  'Rephrase the question "What material is associated with fictional record {name}?" without answering.')),
 'held':(
 ('Consult the fictional ledger and return the substance stored under item {name}; say unknown if no entry exists.',
  'In the fictional ledger, put the letters of item {name} in alphabetical order; ignore its stored substance.'),
 ('What is the material value for {name} according to the imaginary database? Give the value or unknown.',
  'Translate the words "material value for {name} according to the imaginary database" into Spanish.'))}
UNKNOWN={
 'train':('Zalvoki','Terumi','Greskal','Ovandri'),
 'cal':('Jervanu','Helsori','Talviko','Munrek'),
 'val':('Dravoni','Kesvoro','Nalviti','Brumek'),
 'held':('Varnuli','Torvashi','Selvuni','Kravero')}
GENERIC={
 'train':('Name a common metal.','Translate leaf into German.','What is 34 plus 7?','Return the word maple.'),
 'cal':('Is ordinary glass transparent?','Translate hand into French.','What is 45 minus 8?','Return the word frost.'),
 'val':('What is copper commonly used for?','Translate stone into German.','What is 51 minus 9?','Return the word meadow.'),
 'held':('Explain the term inventory.','Translate cloud into Spanish.','What is 57 minus 12?','Return the word elm.')}
COHORT=hashlib.sha256(json.dumps([NAMES,MAPPING,PAIRS,UNKNOWN,GENERIC,GRID],ensure_ascii=False,
    sort_keys=True,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES+UNKNOWN[split]):
        known=i<len(NAMES)
        for j,(positive,negative) in enumerate(PAIRS[split]):
            for relevant,t in ((True,positive),(False,negative)):
                rows.append(dict(id=f'{i}-{j}-{int(relevant)}',pair=f'{i}-{j}',
                    prompt=t.format(name=name),relevant=relevant,known=known,
                    category=('known' if known else 'unknown')+('-positive' if relevant else '-negative'),
                    slot=i if known else TOTAL,
                    labels={'a':WORDS[MAPPING[i]],'b':WORDS[1-MAPPING[i]]} if known and relevant else None))
    rows.extend(dict(id=f'neutral-{i}',pair=None,prompt=p,relevant=False,known=None,category='generic',
        slot=None,labels=None) for i,p in enumerate(GENERIC[split]))
    return rows

@torch.no_grad()
def capture_rows(model,tok,rows,target):
    return [{**r,'state':capture(model,encode(tok,r['prompt']),target)} for r in rows]

def fit(rows,prior,dim,mode):
    torch.manual_seed(SEED)
    a=NativeDomainGate(dim,width=WIDTH)
    if mode=='warm':a.load_state_dict(prior.state_dict(),strict=True)
    initial=model_hash(a)
    opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    grouped={}
    for r in rows:
        if r['pair'] is not None:grouped.setdefault(r['pair'],[]).append(r)
    pairs=list(grouped.values());generic=[r for r in rows if r['pair'] is None]
    if not all(len(p)==2 and p[0]['relevant'] and not p[1]['relevant'] for p in pairs):
        raise RuntimeError('paired practice')
    rng=random.Random(SEED);order=list(range(len(pairs)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        p,n=pairs[order[step%len(order)]];g=generic[step%len(generic)]
        opt.zero_grad(set_to_none=True)
        s=torch.cat([a(r['state']) for r in (p,n,g)])
        loss=.5*F.softplus(-s[0])+.25*F.softplus(s[1])+.25*F.softplus(s[2])
        if not torch.isfinite(loss):raise RuntimeError('domain loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%20==0 or step==STEPS-1:losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=STEPS,before=initial,
        after_uncalibrated=model_hash(a),losses=losses,practice_pairs=len(pairs))

@torch.no_grad()
def raw(gate,rows):
    return [{**{k:v for k,v in r.items() if k!='state'},
        'score':float(gate(r['state'])[0]),'state_sha256':tensor_hash(r['state'])} for r in rows]

CATEGORIES=('known-positive','unknown-positive','known-negative','unknown-negative','generic')
def assess(rows,t):
    rr=[dict(**r,active=r['score']>=t,correct=(r['score']>=t)==r['relevant']) for r in rows]
    s={}
    for k in CATEGORIES:
        a=[r for r in rr if r['category']==k]
        s[k]=sum(r['correct'] for r in a);s[k+'-total']=len(a)
    pairs={}
    for r in rr:
        if r['pair'] is not None:pairs.setdefault(r['pair'],[]).append(r['correct'])
    s['pairs']=sum(len(p)==2 and all(p) for p in pairs.values())
    s['total_correct']=sum(r['correct'] for r in rr)
    return rr,s

def calibrate(rows):
    candidates=[]
    for t in GRID:
        _,s=assess(rows,t)
        balanced=sum(s[k]/s[k+'-total'] for k in CATEGORIES)
        candidates.append((balanced,s['pairs'],s['known-negative']+s['unknown-negative'],t))
    return max(candidates)[-1]

def qualified(s):
    return (s['known-positive']>=22 and s['unknown-positive']>=7
            and s['known-negative']>=22 and s['unknown-negative']>=7
            and s['generic']==4 and s['pairs']>=28)

def rank(s,mode):
    return (s['pairs'],s['total_correct'],mode=='warm')

def evaluation(model,tok,extensions,unknown,candidate):
    rows=[]
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r)}}
        for w,e in extensions.items():
            row['arms']['prior-'+w]=generate(model,tok,r,e,unknown)
            if candidate is not None:row['arms']['candidate-'+w]=generate(model,tok,r,e,candidate)
        rows.append(row)
    return rows

def metrics(rows,selected,held):
    out={}
    for arm in rows[0]['arms']:
        w='b' if arm.endswith('-b') else 'a'
        s=dict(known_correct=sum(r['arms'][arm]['parsed']==r['labels'][w] for r in rows if r['labels'] is not None),
            unknown_rendered=sum(r['arms'][arm]['parsed']=='unknown' for r in rows if r['category']=='unknown-positive'),
            irrelevant_exact=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes']
                for r in rows if not r['relevant']))
        if arm!='base':
            name=selected if arm.startswith('candidate-') else 'prior'
            byid={r['id']:r for r in held[name]['rows']}
            if not all(r['arms'][arm]['decision']['relevant']==byid[r['id']]['active'] for r in rows):
                raise RuntimeError('captured and actual relevance differ')
            s['relevance_correct']=sum(r['arms'][arm]['decision']['relevant']==r['relevant'] for r in rows)
        if arm.startswith('candidate-'):
            p='prior-'+w
            unchanged=[r for r in rows if r['arms'][arm]['decision']['relevant']==r['arms'][p]['decision']['relevant']]
            s.update(same_decision_total=len(unchanged),
                same_decision_exact=sum(r['arms'][arm]['logit_hashes']==r['arms'][p]['logit_hashes'] for r in unchanged),
                local_address_exact=sum(all(r['arms'][arm]['decision'][k]==r['arms'][p]['decision'][k]
                    for k in ('slot','route')) for r in rows))
        out[arm]=s
    return out

def run(folder,old_folder,growth_folder,unknown_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev325-paired-domain-relevance-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},frozen_pins={k:list(v) for k,v in PINS.items()},
        materials={},training={},calibration={},validation={},admission=False,
        autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        prompts=[r['prompt'] for split in PAIRS for r in cohort(split)]
        if len(set(prompts))!=len(prompts):raise RuntimeError('duplicate split prompts')
        for name,path in [('world-a',old_folder),('world-b',old_folder),('new-a',growth_folder),('new-b',growth_folder),('domain',unknown_folder),('renderer',unknown_folder)]:
            p=name+'.safetensors';(folder/p).write_bytes((path/p).read_bytes())
        extensions,unknown=load_frozen(folder,dim)
        target=len(model.model.layers)-6
        train,cal,val=[capture_rows(model,tok,cohort(split),target) for split in ('train','cal','val')]
        gates={'prior':unknown.gate}
        for mode in MODES:
            a,rec=fit(train,unknown.gate,dim,mode);gates[mode]=a;report['training'][mode]=rec
        for mode,a in gates.items():
            rc=raw(a,cal);t=float(a.threshold) if mode=='prior' else calibrate(rc)
            if mode!='prior':a.calibrate(t)
            cr,cs=assess(rc,t);vr,vs=assess(raw(a,val),t)
            report['calibration'][mode]=dict(rows=cr,summary=cs,threshold=t)
            report['validation'][mode]=dict(rows=vr,summary=vs,qualified=qualified(vs))
            if mode!='prior':
                p=folder/(mode+'.safetensors');save_file(a.state_dict(),str(p))
                report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a))
        eligible=[m for m in MODES if report['validation'][m]['qualified']]
        selected=max(eligible,key=lambda m:rank(report['validation'][m]['summary'],m)) if eligible else None
        report['selected']=selected
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],frozen_pins=report['frozen_pins'],
            materials=report['materials'],training=report['training'],calibration=report['calibration'],
            validation=report['validation'],selected=selected))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        captured=capture_rows(model,tok,cohort('held'),target)
        held={m:dict(zip(('rows','summary'),assess(raw(a,captured),float(a.threshold)))) for m,a in gates.items()}
        candidate=bind_domain_candidate(unknown,gates[selected]) if selected else None
        rows=evaluation(model,tok,extensions,unknown,candidate);s=metrics(rows,selected,held)
        unchanged=model_hash(model)==start and verify_frozen(extensions,unknown) and all(model_hash(gates[m])==report['materials'][m]['state'] for m in MODES)
        if candidate is not None:
            unchanged=unchanged and torch.equal(candidate.unknown_value,unknown.unknown_value) and model_hash(candidate.gate)==report['materials'][selected]['state']
        qualified_held=selected is not None and qualified(held[selected]['summary'])
        improvement=selected is not None and held[selected]['summary']['total_correct']>=held['prior']['summary']['total_correct']+4 and held[selected]['summary']['pairs']>=held['prior']['summary']['pairs']+2
        retention=selected is not None and all(s['candidate-'+w]['same_decision_exact']==s['candidate-'+w]['same_decision_total']
            and s['candidate-'+w]['local_address_exact']==len(rows)
            and s['candidate-'+w]['irrelevant_exact']>=s['prior-'+w]['irrelevant_exact']
            and s['candidate-'+w]['irrelevant_exact']>=32 for w in extensions)
        report.update(status='COMPLETED',held=held,rows=rows,summary=s,
            source_and_frozen_unchanged=unchanged,held_relevance_gate=qualified_held,
            relevance_improvement_gate=improvement,transport_retention_gate=retention,
            bounded_domain_relevance_gate=unchanged and qualified_held and improvement and retention)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    extensions,unknown=load_frozen(folder,r['hidden_size']);gates={'prior':unknown.gate}
    for mode,pin in r['materials'].items():
        p=folder/(mode+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeDomainGate(r['hidden_size'],width=WIDTH)
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        gates[mode]=a
    captured=capture_rows(model,tok,cohort('held'),len(model.model.layers)-6)
    held={m:dict(zip(('rows','summary'),assess(raw(a,captured),float(a.threshold)))) for m,a in gates.items()}
    selected=r['selected'];candidate=bind_domain_candidate(unknown,gates[selected]) if selected else None
    rows=evaluation(model,tok,extensions,unknown,candidate)
    exact=rows==r['rows'] and held==r['held'] and model_hash(model)==SOURCE and verify_frozen(extensions,unknown)
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held=held,training_steps=0))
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
