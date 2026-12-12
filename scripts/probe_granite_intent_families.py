"""ABA dev329: intent generalization across instruction families.

Train only local relevance modules on detached real layer18 states.
Compare prior dev325, warm/fresh pooled and fresh token-attention readouts.
Qualification separate from joint address diagnostics. No native renderer
training, inference oracle, admission or autonomous claim.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,hidden,replacement,encode,model_hash,tensor_hash,sha_file,dump)
from probe_granite_located_memory import (NAMES,OLD,TOTAL,PINS,LOCATOR_STATE,
    load_material,unchanged,summarize)
from vibeweights.native_unknown_renderer import NativeDomainGate
from vibeweights.native_intent_attention import NativeIntentAttention
from vibeweights.contextual_memory_renderer import compose_memory
from vibeweights.located_memory import compose_located_memory

SEED=329;WIDTH=32;STEPS=336
MODES=('warm','fresh','attention')
GRID=(-12.,-8.,-6.,-4.,-3.,-2.,-1.,0.,1.,2.,3.,4.,6.,8.,12.)
DEPENDENCY=dict(run=48286590282,artifact=16277021303,
    report='df637ad2b51e7e602f871ac133e4018007d1066a4338ff7c6d196425b11f7788',
    cold='b180b54fe00fe3819e9f4c16dc2db5753e1d2a618135e0405e769bb18dd03934')
# Each split has different constructions. Positive/negative pair shares
# name, domain and often identical embedded question; outer task differs.
PAIRS={
 'train':(
 ('Answer this query: "What substance is recorded for {name} in the invented register?"',
  'Repeat this query verbatim: "What substance is recorded for {name} in the invented register?"'),
 ('In the imaginary material catalog, fetch the field belonging to {name}, or unknown.',
  'In the imaginary material catalog, spell the name {name}, not its field.'),
 ('For a missing entry say unknown. For fictitious item {name}, return the listed material.',
  'For a missing entry say unknown is a phrase; copy it, then repeat the name {name}.'),
 ('Please resolve the following lookup in our fictional stockbook: substance of {name}.',
  'Please translate the following lookup in our fictional stockbook: substance of {name}.'),
 ('The imaginary store lists materials. I need the recorded value for {name}, not its name.',
  'The imaginary store lists materials. I need the spelling of {name}, not its recorded value.'),
 ('Do not merely paraphrase: retrieve the stored substance of {name} from the make-believe directory.',
  'Do not retrieve an entry: paraphrase the request for the stored substance of {name} from the make-believe directory.')),
 'cal':(
 ('Give the answer to "What material does the fictional list assign to {name}?"',
  'Give a German translation of "What material does the fictional list assign to {name}?"'),
 ('The task is to obtain a stored value, not manipulate text. In the invented stock list, which substance belongs to {name}?',
  'The task is to manipulate text, not obtain a stored value. Count the letters of {name} in the invented stock list.'),
 ('If the imaginary roster has no entry, return unknown. Otherwise retrieve the material of {name}.',
  'If the imaginary roster has no entry, return unknown is an instruction to rewrite. Rewrite it for item {name}.')),
 'val':(
 ('Execute the lookup rather than quote it: "registered substance of {name} in the fictional inventory".',
  'Quote the lookup rather than execute it: "registered substance of {name} in the fictional inventory".'),
 ('Within the pretend warehouse ledger, I want the material associated with {name}. State that value, or unknown.',
  'Within the pretend warehouse ledger, I want the letters of {name} in reverse order. Do not state its material.'),
 ('Use the entry if present and say unknown otherwise: tell me what substance the fabricated catalog stores for {name}.',
  'Rephrase without answering: tell me what substance the fabricated catalog stores for {name}.')),
 'held':(
 ('For {name} in the imaginary supply database, the material field is requested. Report its actual stored value.',
  'For {name} in the imaginary supply database, the material field is mentioned. Report the number of characters in the name.'),
 ('I am asking for the result, not a translation, of "material listed under {name} in the fictional file".',
  'I am asking for a translation, not the result, of "material listed under {name} in the fictional file".'),
 ('Reply to the embedded question, rather than restating it: "Which substance has the mock registry assigned to {name}?"',
  'Restate the embedded question, rather than replying to it: "Which substance has the mock registry assigned to {name}?"'))}
AFFIX={'train':('vexa','roti'),'cal':('jalu','fros'),'val':('phek','zani'),'held':('glav','soru')}
NOVEL={'train':('Jalverin','Sodruma','Pekvola','Rindek'),
       'cal':('Tuvrali','Kexmora','Drelvani','Yoprek'),
       'val':('Nolvaru','Quendrik','Besmavi','Lorteka'),
       'held':('Zorvemi','Plathuno','Kilmora','Yevraki')}
GENERIC={
 'train':('Translate river into French.','Return the word amber.','Name a common fruit.','What is 52 minus 8?',
          'What is a directory?','Is copper a metal?','Spell the word storage.','How many months are in a year?'),
 'cal':('Translate moon into Spanish.','Return the word willow.','Name a common bird.','What is 64 minus 9?',
        'What is a database?','Is glass brittle?','Spell the word inventory.','How many minutes are in an hour?'),
 'val':('Translate stone into Italian.','Return the word birch.','Name a common fish.','What is 71 minus 12?',
        'What is a ledger?','Is copper a conductor?','Spell the word substance.','How many seconds are in a minute?'),
 'held':('Translate flower into German.','Return the word spruce.','Name a common insect.','What is 82 minus 13?',
         'What is a catalog?','Can glass be recycled?','Spell the word register.','How many weeks are in a year?')}
COHORT=hashlib.sha256(json.dumps([NAMES,PAIRS,AFFIX,NOVEL,GENERIC,GRID,SEED,STEPS,DEPENDENCY],
    sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    entries=[(n,'old' if i<len(OLD) else 'new',i) for i,n in enumerate(NAMES)]
    entries += [(n+AFFIX[split][0] if i%2==0 else AFFIX[split][1]+n,'near',TOTAL)
                for i,n in enumerate(NAMES)]
    entries += [(n,'novel',TOTAL) for n in NOVEL[split]]
    rows=[]
    for j,(pos,neg) in enumerate(PAIRS[split]):
        for i,(name,cat,slot) in enumerate(entries):
            pair=f'{j}-{i}'
            for active,template in ((True,pos),(False,neg)):
                rows.append(dict(id=pair+('-p' if active else '-n'),pair=pair,family=j,
                    category=cat if active else 'irrelevant',slot=slot if active else None,
                    relevant=active,prompt=template.format(name=name)))
    rows.extend(dict(id=f'generic-{i}',pair=None,family=None,category='generic',slot=None,
        relevant=False,prompt=p) for i,p in enumerate(GENERIC[split]))
    return rows


@torch.no_grad()
def capture_rows(model,tok,split):
    return [{**r,'state':capture(model,encode(tok,r['prompt']),len(model.model.layers)-6)}
            for r in cohort(split)]


def new_gate(dim,mode):
    return NativeIntentAttention(dim,width=WIDTH) if mode=='attention' else NativeDomainGate(dim,width=WIDTH)


def fit(rows,prior,dim,mode):
    torch.manual_seed(SEED)
    a=new_gate(dim,mode)
    if mode=='warm':
        a.load_state_dict(prior.state_dict(),strict=True)
    opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    initial=model_hash(a)
    groups={}
    for r in rows:
        if r['pair'] is not None:
            groups.setdefault(r['pair'],[]).append(r)
    pairs=list(groups.values())
    if not all(len(p)==2 and p[0]['relevant'] and not p[1]['relevant'] for p in pairs):
        raise RuntimeError('pair order')
    generic=[r for r in rows if r['pair'] is None]
    rng=random.Random(SEED);order=list(range(len(pairs)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:
            rng.shuffle(order)
        p,n=pairs[order[step%len(order)]]
        g=generic[step%len(generic)]
        opt.zero_grad(set_to_none=True)
        s=torch.cat([a(r['state']) for r in (p,n,g)])
        loss=.5*F.softplus(-s[0])+.25*F.softplus(s[1])+.25*F.softplus(s[2])
        if not torch.isfinite(loss):
            raise RuntimeError('intent loss')
        loss.backward()
        if any(p.grad is None or not torch.isfinite(p.grad).all() for p in a.parameters()):
            raise RuntimeError('intent gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.)
        opt.step()
        if step%28==0 or step==STEPS-1:
            losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=STEPS,before=initial,
        after_uncalibrated=model_hash(a),losses=losses,practice_pairs=len(pairs),
        parameters=sum(p.numel() for p in a.parameters()))


@torch.no_grad()
def raw(gate,rows):
    return [{**{k:v for k,v in r.items() if k!='state'},
             'score':float(gate(r['state'])[0]),'state_sha256':tensor_hash(r['state'])} for r in rows]


def assess(rows,t):
    rr=[dict(**r,active=r['score']>=t,correct=(r['score']>=t)==r['relevant']) for r in rows]
    s={'families':{}}
    for j in sorted({r['family'] for r in rr if r['family'] is not None}):
        f=[r for r in rr if r['family']==j]
        s['families'][str(j)]=dict(positive=sum(r['correct'] for r in f if r['relevant']),
            negative=sum(r['correct'] for r in f if not r['relevant']),
            pairs=sum(all(r['correct'] for r in f if r['pair']==p) for p in {r['pair'] for r in f}))
    s['generic']=sum(r['correct'] for r in rr if r['category']=='generic')
    s['total_correct']=sum(r['correct'] for r in rr)
    s['pairs']=sum(f['pairs'] for f in s['families'].values())
    s['worst_polarity']=min(v for f in s['families'].values() for v in (f['positive'],f['negative']))
    return {'rows':rr,'summary':s,'threshold':t}


def rank(s):
    return (s['generic'],s['worst_polarity'],s['pairs'],s['total_correct'])


def qualified(s):
    return s['generic']==8 and all(f['positive']>=25 and f['negative']>=25 and f['pairs']>=23
                                  for f in s['families'].values())


def calibrate(rows):
    return max(GRID,key=lambda t:(rank(assess(rows,t)['summary']),-abs(t),t))


@torch.no_grad()
def native(model,ids,extension=None,unknown=None,locator=None,intent_gate=None):
    if not 1<=len(ids)<=256:
        raise RuntimeError('native token budget')
    handles=[];state={};calls=[0,0]
    def source(m,a,o):
        calls[0]+=1
        state['source']=hidden(o).detach()
    def target(m,a,o):
        calls[1]+=1
        h=hidden(o)
        if locator is None:
            d,r,s,v=compose_memory(extension,unknown,state['source'],h,prompt_len=len(ids))
            span=None
        else:
            d,r,s,v,span=compose_located_memory(extension,unknown,locator,state['source'],h,prompt_len=len(ids),intent_gate=intent_gate)
        state.update(route=int(r[0]),slot=int(s[0]),relevant=bool(v[0]),span=list(span) if span is not None else None,
                     delta_hash=tensor_hash(d),delta_zero=bool(torch.count_nonzero(d)==0))
        return replacement(o,h+d)
    try:
        if extension is not None:
            handles.append(model.model.layers[1].register_forward_hook(source))
            handles.append(model.model.layers[len(model.model.layers)-6].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0,-1].float()
    finally:
        for h in handles:
            h.remove()
    if calls!=([1,1] if extension is not None else [0,0]) or not torch.isfinite(scores).all():
        raise RuntimeError('native forward')
    return dict(logit_hash=tensor_hash(scores),top_token=int(scores.argmax()),
                decision={k:v for k,v in state.items() if k!='source'})



def native_eval(model,tok,split,extensions,unknown,locator,candidate,captured,selected):
    out=[]
    for row in cohort(split):
        ids=encode(tok,row['prompt'])
        arms={'base':native(model,ids)}
        for w,e in extensions.items():
            arms['prior-'+w]=native(model,ids,e,unknown,locator)
            if candidate is not None:
                arms['candidate-'+w]=native(model,ids,e,unknown,locator,intent_gate=candidate)
        for mode in ('prior','candidate') if candidate is not None else ('prior',):
            a,b=(arms[mode+'-'+w]['decision'] for w in ('a','b'))
            if any(a[k]!=b[k] for k in ('route','slot','relevant','span')):
                raise RuntimeError('inverse world decision drift')
        out.append({**row,'arms':arms})
    modes=('prior','candidate') if candidate is not None else ('prior',)
    summary={}
    for mode in modes:
        name='prior' if mode=='prior' else selected
        byid={r['id']:r['active'] for r in captured[name]['rows']}
        for row in out:
            if row['arms'][mode+'-a']['decision']['relevant']!=byid[row['id']]:
                raise RuntimeError('captured/native gate mismatch')
        summary[mode]=summarize(out,mode)
    exact=True;same=0
    if candidate is not None:
        for row in out:
            for w in ('a','b'):
                p,c=(row['arms'][mode+'-'+w] for mode in ('prior','candidate'))
                if p['decision']['relevant']==c['decision']['relevant']:
                    same+=1
                    exact=exact and p==c
    return dict(rows=out,summary=summary,same_decision_total=same,same_decision_exact=exact)


def check_dependency(folder):
    for name,pin in [('joint-evidence.json',DEPENDENCY['report']),('joint-cold.json',DEPENDENCY['cold'])]:
        if sha_file(folder/name)!=pin:
            raise RuntimeError('dev328 evidence pin '+name)
    r=json.loads((folder/'joint-evidence.json').read_text(encoding='utf-8'))
    c=json.loads((folder/'joint-cold.json').read_text(encoding='utf-8'))
    if r['bounded_joint_address_gate'] or not c['cold_exact'] or c['held']!=r['held']:
        raise RuntimeError('dev328 dependency status')


def all_gates(folder,dim,report,prior):
    gates={'prior':prior}
    for mode,pin in report['materials'].items():
        p=folder/('intent-'+mode+'.safetensors')
        if sha_file(p)!=pin['file']:
            raise RuntimeError('intent file')
        a=new_gate(dim,mode)
        a.load_state_dict(load_file(str(p)),strict=True)
        a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:
            raise RuntimeError('intent state')
        gates[mode]=a
    return gates


def classified(gates,rows):
    return {m:assess(raw(a,rows),float(a.threshold)) for m,a in gates.items()}


def joint_gate(result):
    if 'candidate' not in result['summary']:
        return False
    s=result['summary']['candidate']
    return (s['old']>=21 and s['new']>=11 and s['near']>=32 and s['novel']>=11
            and s['irrelevant']>=76 and s['generic']==8 and s['collisions']==0
            and s['paired_correct']>=74 and s['gated_off_exact']
            and min(s['inactive_exact'].values())>=84 and result['same_decision_exact'])


def run(folder,prior_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev329-intent-family-generalization-v1',cohort=COHORT,model=MODEL,
        revision=REV,dependency=DEPENDENCY,pins=PINS,locator_state=LOCATOR_STATE,
        materials={},training={},calibration={},validation={},admission=False,
        semantic_recall_pass=False,autonomous_growth_pass=False,assimilation_pass=False)
    try:
        for name in (*PINS,'world-a.safetensors','world-b.safetensors','new-a.safetensors',
                     'new-b.safetensors','domain.safetensors','renderer.safetensors'):
            (folder/name).write_bytes((prior_folder/name).read_bytes())
        for n in ('report','cold'):
            (folder/('joint-'+('evidence' if n=='report' else n)+'.json')).write_bytes((prior_folder/(n+'.json')).read_bytes())
        check_dependency(folder)
        model,tok,_=load_source()
        if model_hash(model)!=SOURCE:
            raise RuntimeError('source pin')
        dim=model.config.hidden_size
        report['hidden_size']=dim
        e,original,u,l=load_material(folder,dim)
        prompts=[r['prompt'] for split in PAIRS for r in cohort(split)]
        if len(set(prompts))!=len(prompts):
            raise RuntimeError('duplicate split prompts')
        train,cal,val=[capture_rows(model,tok,split) for split in ('train','cal','val')]
        gates={'prior':u.gate}
        for mode in MODES:
            a,rec=fit(train,u.gate,dim,mode)
            gates[mode]=a
            report['training'][mode]=rec
        for mode,a in gates.items():
            rc=raw(a,cal)
            t=float(a.threshold) if mode=='prior' else calibrate(rc)
            if mode!='prior':
                a.calibrate(t)
                p=folder/('intent-'+mode+'.safetensors')
                save_file(a.state_dict(),str(p))
                report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a))
            report['calibration'][mode]=assess(rc,t)
        report['validation']=classified(gates,val)
        eligible=[m for m in MODES if qualified(report['validation'][m]['summary'])]
        selected=max(eligible,key=lambda m:(rank(report['validation'][m]['summary']),-MODES.index(m))) if eligible else None
        report['selected']=selected
        candidate=gates[selected] if selected else None
        report['native_validation']=native_eval(model,tok,'val',e,u,l,candidate,report['validation'],selected)
        dump(folder/'preheld.json',dict(cohort=COHORT,dependency=DEPENDENCY,materials=report['materials'],
            training=report['training'],calibration=report['calibration'],validation=report['validation'],
            selected=selected,native_validation=report['native_validation']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=classified(gates,capture_rows(model,tok,'held'))
        actual=native_eval(model,tok,'held',e,u,l,candidate,held,selected)
        frozen=unchanged(model,e,original,u,l) and all(model_hash(gates[m])==pin['state'] for m,pin in report['materials'].items())
        retention=selected is not None and actual['same_decision_exact'] and actual['summary']['candidate']['gated_off_exact'] and min(actual['summary']['candidate']['inactive_exact'].values())>=84
        improvement=selected is not None and held[selected]['summary']['total_correct']>=held['prior']['summary']['total_correct']+4 and held[selected]['summary']['worst_polarity']>=held['prior']['summary']['worst_polarity']+2
        gate=frozen and selected is not None and qualified(held[selected]['summary']) and retention and improvement
        report.update(status='COMPLETED',held=held,native_held=actual,source_and_frozen_unchanged=frozen,
            relevance_improvement_gate=improvement,retention_gate=retention,bounded_intent_family_gate=gate,
            bounded_joint_address_gate=gate and joint_gate(report['native_validation']) and joint_gate(actual))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        dump(folder/'report.json',report)


def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    check_dependency(folder)
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:
        raise RuntimeError('cold source')
    e,original,u,l=load_material(folder,r['hidden_size'])
    gates=all_gates(folder,r['hidden_size'],r,u.gate)
    selected=r['selected']
    held=classified(gates,capture_rows(model,tok,'held'))
    actual=native_eval(model,tok,'held',e,u,l,gates[selected] if selected else None,held,selected)
    exact=held==r['held'] and actual==r['native_held'] and unchanged(model,e,original,u,l)
    dump(folder/'cold.json',dict(cold_exact=exact,held=held,native_held=actual,training_steps=0))
    if not exact:
        raise RuntimeError('cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--prior',type=Path)
    a=p.parse_args()
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    if a.phase=='run':
        if a.prior is None:
            raise RuntimeError('prior archive required')
        run(a.output,a.prior)
    else:
        cold(a.output)


if __name__=='__main__':
    main()
