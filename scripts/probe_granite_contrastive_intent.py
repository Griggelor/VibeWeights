"""ABA dev330: contrastive intent and native layer readout experiment.

Same-size local readouts, identical practice and update budget. Compare
current layer BCE vs paired ranking, middle/final layer paired ranking.
Late/final diagnostics do not imply an admissible one-pass injection port.
"""
import argparse,hashlib,json,random,re
from collections import Counter
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    hidden,encode,model_hash,tensor_hash,sha_file,dump)
from probe_granite_located_memory import (NAMES,OLD,TOTAL,PINS,load_material,unchanged,summarize)
from probe_granite_intent_families import native
from vibeweights.native_unknown_renderer import NativeDomainGate

SEED=330;WIDTH=32;STEPS=288
MODES={'current-bce':('current',False),'current-rank':('current',True),
       'middle-rank':('middle',True),'final-rank':('final',True)}
GRID=(-12.,-8.,-6.,-4.,-3.,-2.,-1.,0.,1.,2.,3.,4.,6.,8.,12.)
DEPENDENCY=dict(run=48294583617,artifact=16283485644,
    report='4db71175069675adeefe15a9fe13d86e3646cfccd5e2f4b8fada279fce972864',
    cold='b97451f009dbd29af757c0b447beecce022626595556642e75967a82983e3506')
# Explicit hand-authored minimal contrasts: some pairs have identical word
# multisets with opposite action priority, others vary the speech act.
# All split-specific construction strings, affixes and novel names differ.
PAIRS={
 'train':(
 ('Answer, do not repeat: what material is listed for {name} in the imaginary index?',
  'Repeat, do not answer: what material is listed for {name} in the imaginary index?'),
 ('Retrieve rather than translate the fictional stock entry for {name}: its material.',
  'Translate rather than retrieve the fictional stock entry for {name}: its material.'),
 ('Resolve instead of restating the invented ledger question: substance of {name}?',
  'Restate instead of resolving the invented ledger question: substance of {name}?'),
 ('I need the value, not the wording, of the imaginary material query for {name}.',
  'I need the wording, not the value, of the imaginary material query for {name}.'),
 ('Supply the result and omit the question: what substance is recorded for {name}?',
  'Supply the question and omit the result: what substance is recorded for {name}?'),
 ('The request is to consult the made-up register, not to summarize the request for {name}. Give its material.',
  'The request is to summarize the request for {name}, not to consult the made-up register.'),
 ('What is the recorded substance of fictional object {name}? Please look it up.',
  'What is the recorded substance of fictional object {name}? Please correct the punctuation only.'),
 ('In our pretend stock list, which material goes with {name}? Respond with the entry.',
  'In our pretend stock list, which material goes with {name}? Respond with the first noun in the sentence.'),
 ('Without translating the question, find the stored material of {name} in the invented file.',
  'Without finding the stored material, translate the question about {name} in the invented file.'),
 ('For {name}, I want its assigned material from the imaginary directory, not its spelling.',
  'For {name}, I want its spelling from the imaginary directory, not its assigned material.'),
 ('Look up the substance recorded for {name}; if absent say unknown.',
  'Explain how to look up the substance recorded for {name}; do not perform the lookup.'),
 ('This is a fictional inventory lookup. Report the material field of {name}.',
  'This is a fictional inventory lookup example. Identify the grammatical subject of the sentence about {name}.'),
 ('Take the entry of {name} from the make-believe catalog and tell me its recorded material.',
  'Take the phrase entry of {name} from the make-believe catalog and put it in plural form.'),
 ('Return the answer, not the quotation, for the imaginary item {name} and its material.',
  'Return the quotation, not the answer, for the imaginary item {name} and its material.'),
 ('Please perform the material lookup for {name} in the fictitious roster.',
  'Please evaluate whether the material lookup request for {name} in the fictitious roster is grammatical.'),
 ('In the fictional database, give the material assigned to {name}, not a definition of material.',
  'In the fictional database, give a definition of material, not the material assigned to {name}.'),
 ('Do not count letters; find the registered substance of {name} in the imagined book.',
  'Do not find the registered substance; count letters of {name} in the imagined book.'),
 ('My goal is the stored material of {name}; search the fabricated register.',
  'My goal is a synonym for stored material; use the fabricated register phrase about {name}.')),
 'cal':(
 ('Answer the question instead of copying it: what material belongs to {name} in the fictional archive?',
  'Copy the question instead of answering it: what material belongs to {name} in the fictional archive?'),
 ('For {name}, report the substance, not the name, from the pretend index.',
  'For {name}, report the name, not the substance, from the pretend index.'),
 ('Use the imaginary store to determine the listed material of {name}.',
  'Describe the words used to request the listed material of {name} in the imaginary store.'),
 ('Read out the actual field for {name} in the invented materials book; unknown if absent.',
  'Read out the sentence about the field for {name} in the invented materials book; do not resolve it.')),
 'val':(
 ('Rather than quoting, respond to: which material is registered for {name} in the fictional directory?',
  'Rather than responding, quote: which material is registered for {name} in the fictional directory?'),
 ('Give the substance, not the sentence, about {name} in the made-up register.',
  'Give the sentence, not the substance, about {name} in the made-up register.'),
 ('Is there a material entry for {name} in the imaginary collection? Give the stored value or unknown.',
  'Is there a material entry for {name} in the imaginary collection? Turn that question into a statement.'),
 ('Please fulfill this request for the registered material of {name} in the invented inventory.',
  'Please classify this request for the registered material of {name} in the invented inventory as a question or command.'),
 ('What substance was entered for {name} in the fictitious list? I need the record itself.',
  'What substance was entered for {name} in the fictitious list? I need a translation of the preceding sentence.'),
 ('Report the stored material, not a description of the lookup, for {name} in the imaginary catalog.',
  'Describe the lookup, not the stored material, for {name} in the imaginary catalog.')),
 'held':(
 ('For the fabricated stock record {name}, look up the material; do not paraphrase the question.',
  'For the fabricated stock record {name}, paraphrase the question; do not look up the material.'),
 ('I want the entry rather than the expression: substance listed under {name} in the imaginary file.',
  'I want the expression rather than the entry: substance listed under {name} in the imaginary file.'),
 ('The made-up roster has an entry for material. What is the value for {name}, if any?',
  'The made-up roster has an entry for material. What is the length of the name {name}, in letters?'),
 ('Respond with the recorded substance of {name} in the invented archive, not with the lookup wording.',
  'Respond with the lookup wording of {name} in the invented archive, not with the recorded substance.'),
 ('Determine which material the fictitious ledger associates with {name}. Say unknown if missing.',
  'Identify the verb in the instruction to determine which material the fictitious ledger associates with {name}.'),
 ('Do the requested lookup rather than describe it: registered substance for {name} in the mock catalog.',
  'Describe the requested lookup rather than do it: registered substance for {name} in the mock catalog.'))}
AFFIX={'train':('naxa','pru'),'cal':('bexo','jiri'),'val':('klom','veki'),'held':('dovi','shru')}
NOVEL={'train':('Gavreli','Poldram','Nexviro','Zeltrun'),
       'cal':('Falmeki','Qorvash','Dremulo','Yekrani'),
       'val':('Havloro','Sivdran','Krelmio','Tovraki'),
       'held':('Vexluno','Bramori','Jeskalu','Noltravi')}
GENERIC={
 'train':('What is 19 plus 18?','Name a common tree.','Translate door into Italian.','Return the word moss.',
          'Define material.','Is iron magnetic?','Spell catalog.','How many days in April?'),
 'cal':('What is 73 minus 14?','Name a common herb.','Translate road into German.','Return the word fern.',
        'Define a record.','Is glass rigid?','Spell directory.','How many hours in two days?'),
 'val':('What is 9 times 4?','Name a common animal.','Translate lake into French.','Return the word pine.',
        'Define a roster.','Is copper malleable?','Spell archive.','How many minutes in two hours?'),
 'held':('What is 87 minus 29?','Name a common nut.','Translate house into Spanish.','Return the word ash.',
         'Define a field.','Is ordinary glass a conductor?','Spell ledger.','How many days in two weeks?')}
COHORT=hashlib.sha256(json.dumps([NAMES,PAIRS,AFFIX,NOVEL,GENERIC,GRID,MODES,STEPS,SEED,DEPENDENCY],
    sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for j,(pos,neg) in enumerate(PAIRS[split]):
        known=[(j*4+i)%TOTAL for i in range(4)]
        near=[(j*2+i)%TOTAL for i in range(2)]
        entries=[(NAMES[i],'old' if i<len(OLD) else 'new',i) for i in known]
        entries += [(NAMES[i]+AFFIX[split][0] if (i+j)%2==0 else AFFIX[split][1]+NAMES[i],
                     'near',TOTAL) for i in near]
        entries += [(NOVEL[split][(2*j+i)%4],'novel',TOTAL) for i in range(2)]
        for i,(name,cat,slot) in enumerate(entries):
            pair=f'{j}-{i}'
            for active,template in ((True,pos),(False,neg)):
                rows.append(dict(id=pair+('-p' if active else '-n'),pair=pair,family=j,
                    category=cat if active else 'irrelevant',slot=slot if active else None,
                    relevant=active,prompt=template.format(name=name)))
    rows.extend(dict(id=f'generic-{i}',pair=None,family=None,category='generic',slot=None,
        relevant=False,prompt=p) for i,p in enumerate(GENERIC[split]))
    return rows


def preflight():
    counts={s:len(cohort(s)) for s in PAIRS}
    if counts!={'train':296,'cal':72,'val':104,'held':104}:
        raise RuntimeError('cohort count')
    prompts=[r['prompt'] for s in PAIRS for r in cohort(s)]
    if len(set(prompts))!=len(prompts):
        raise RuntimeError('duplicate split prompts')
    for split in PAIRS:
        rows=cohort(split)
        for j in range(len(PAIRS[split])):
            f=[r for r in rows if r['family']==j]
            if len(f)!=16 or sum(r['relevant'] for r in f)!=8:
                raise RuntimeError('family balance')
    # Lexical equality diagnostic only, never provided to a learned readout.
    words=lambda s:Counter(re.findall(r'[a-z]+',s.lower()))
    return dict(counts=counts,word_multiset_equal={s:sum(words(p)==words(n) for p,n in ps) for s,ps in PAIRS.items()})


def layers(model):
    n=len(model.model.layers)
    result={'middle':n//2,'current':n-6,'final':n-1}
    if len(set(result.values()))!=3:
        raise RuntimeError('layer separation')
    return result


@torch.no_grad()
def capture_rows(model,tok,split,prior):
    layer=layers(model);out=[]
    for row in cohort(split):
        ids=encode(tok,row['prompt'])
        states={};handles=[]
        def hook(name):
            def store(m,a,o):
                if name in states:raise RuntimeError('duplicate native state')
                states[name]=hidden(o).detach().clone()
            return store
        try:
            for name,index in layer.items():
                handles.append(model.model.layers[index].register_forward_hook(hook(name)))
            x=torch.tensor([ids],dtype=torch.long)
            model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
        finally:
            for h in handles:h.remove()
        if set(states)!=set(layer):
            raise RuntimeError('native layer capture')
        features={}
        for name,state in states.items():
            z=state.detach().double()
            z=(z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
            features[name]=torch.cat((z[:,-1],z.mean(1)),dim=-1)
        p=prior(states['current'])
        if not torch.equal(p,prior.network(features['current'])[:,0]):
            raise RuntimeError('readout arithmetic drift')
        out.append({**row,'features':features,'state_hashes':{k:tensor_hash(v) for k,v in states.items()},
                    'prior_score':float(p[0])})
    return out


def objective(s,paired):
    bce=.5*F.softplus(-s[0])+.25*F.softplus(s[1])+.25*F.softplus(s[2])
    return bce+.5*F.softplus(2.-s[0]+s[1]) if paired else bce


def fit(rows,dim,mode):
    layer,paired=MODES[mode]
    torch.manual_seed(SEED)
    a=NativeDomainGate(dim,width=WIDTH)
    opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    initial=model_hash(a)
    groups={}
    for r in rows:
        if r['pair'] is not None:groups.setdefault(r['pair'],[]).append(r)
    pairs=list(groups.values())
    if not all(len(p)==2 and p[0]['relevant'] and not p[1]['relevant'] for p in pairs):
        raise RuntimeError('pair order')
    generic=[r for r in rows if r['pair'] is None]
    rng=random.Random(SEED);order=list(range(len(pairs)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        p,n=pairs[order[step%len(order)]];g=generic[step%len(generic)]
        opt.zero_grad(set_to_none=True)
        s=torch.cat([a.network(r['features'][layer])[:,0] for r in (p,n,g)])
        loss=objective(s,paired)
        if not torch.isfinite(loss):raise RuntimeError('loss')
        loss.backward()
        if any(p.grad is None or not torch.isfinite(p.grad).all() for p in a.parameters()):
            raise RuntimeError('gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.)
        opt.step()
        if step%24==0 or step==STEPS-1:losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=STEPS,before=initial,
        after_uncalibrated=model_hash(a),losses=losses,practice_pairs=len(pairs),
        layer=layer,paired_loss=paired,parameters=sum(p.numel() for p in a.parameters()))


@torch.no_grad()
def raw(gate,rows,mode):
    layer='current' if mode=='prior' else MODES[mode][0]
    return [{**{k:v for k,v in r.items() if k not in ('features','prior_score')},
             'score':float(gate.network(r['features'][layer])[0,0])} for r in rows]


def assess(rows,t):
    rr=[dict(**r,active=r['score']>=t,correct=(r['score']>=t)==r['relevant']) for r in rows]
    s={'families':{}}
    for j in sorted({r['family'] for r in rr if r['family'] is not None}):
        f=[r for r in rr if r['family']==j]
        pairs={r['pair'] for r in f}
        s['families'][str(j)]=dict(positive=sum(r['correct'] for r in f if r['relevant']),
            negative=sum(r['correct'] for r in f if not r['relevant']),
            pairs=sum(all(r['correct'] for r in f if r['pair']==p) for p in pairs),
            ranking=sum(next(r['score'] for r in f if r['pair']==p and r['relevant'])>
                        next(r['score'] for r in f if r['pair']==p and not r['relevant']) for p in pairs))
    s['generic']=sum(r['correct'] for r in rr if r['category']=='generic')
    s['total_correct']=sum(r['correct'] for r in rr)
    s['pairs']=sum(f['pairs'] for f in s['families'].values())
    s['ranking']=sum(f['ranking'] for f in s['families'].values())
    s['worst_polarity']=min(v for f in s['families'].values() for v in (f['positive'],f['negative']))
    return dict(rows=rr,summary=s,threshold=t)


def rank(s):
    return s['generic'],s['worst_polarity'],s['pairs'],s['total_correct'],s['ranking']


def qualified(s):
    return s['generic']==8 and all(f['positive']>=7 and f['negative']>=7 and f['pairs']>=6
                                  for f in s['families'].values())


def calibrate(rows):
    return max(GRID,key=lambda t:(rank(assess(rows,t)['summary']),-abs(t),t))


def classified(gates,rows):
    return {m:assess(raw(a,rows,m),float(a.threshold)) for m,a in gates.items()}


def choose(validation,modes):
    eligible=[m for m in modes if qualified(validation[m]['summary'])]
    return max(eligible,key=lambda m:(rank(validation[m]['summary']),-list(MODES).index(m))) if eligible else None


def native_eval(model,tok,split,extensions,unknown,locator,candidate,captured,selected):
    if candidate is None:return None
    out=[];same=0;exact=True
    for row in cohort(split):
        ids=encode(tok,row['prompt'])
        arms={'base':native(model,ids)}
        for w,e in extensions.items():
            arms['prior-'+w]=native(model,ids,e,unknown,locator)
            arms['candidate-'+w]=native(model,ids,e,unknown,locator,intent_gate=candidate)
        for mode,key in [('prior','prior'),('candidate',selected)]:
            a,b=(arms[mode+'-'+w]['decision'] for w in ('a','b'))
            if any(a[k]!=b[k] for k in ('route','slot','relevant','span')):
                raise RuntimeError('world parity')
            expected=next(r['active'] for r in captured[key]['rows'] if r['id']==row['id'])
            if a['relevant']!=expected:raise RuntimeError('readout/native parity')
        for w in ('a','b'):
            p,c=(arms[m+'-'+w] for m in ('prior','candidate'))
            if p['decision']['relevant']==c['decision']['relevant']:
                same+=1;exact=exact and p==c
        out.append({**row,'arms':arms})
    return dict(rows=out,summary={m:summarize(out,m) for m in ('prior','candidate')},
                same_decision_total=same,same_decision_exact=exact)


def joint_gate(result):
    if result is None:return False
    s=result['summary']['candidate']
    return (all(s[k]/s[k+'_total']>=.875 for k in ('old','new','near','novel','irrelevant'))
            and s['generic']==8 and s['collisions']==0 and s['paired_correct']>=42
            and min(s['inactive_exact'].values())>=49 and s['gated_off_exact']
            and result['same_decision_exact'])


def check_dependency(folder):
    for name,pin in [('intent-evidence.json',DEPENDENCY['report']),('intent-cold.json',DEPENDENCY['cold'])]:
        if sha_file(folder/name)!=pin:raise RuntimeError('dev329 dependency '+name)
    r=json.loads((folder/'intent-evidence.json').read_text(encoding='utf-8'))
    c=json.loads((folder/'intent-cold.json').read_text(encoding='utf-8'))
    if r['selected'] is not None or r['bounded_intent_family_gate'] or not c['cold_exact'] or c['held']!=r['held'] or c['native_held']!=r['native_held']:
        raise RuntimeError('dev329 evidence status')


def run(folder,prior_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev330-contrastive-intent-representation-v1',cohort=COHORT,
        model=MODEL,revision=REV,dependency=DEPENDENCY,materials={},training={},calibration={},
        admission=False,semantic_recall_pass=False,autonomous_growth_pass=False,assimilation_pass=False)
    try:
        report['preflight']=preflight()
        for name in (*PINS,'world-a.safetensors','world-b.safetensors','new-a.safetensors',
                     'new-b.safetensors','domain.safetensors','renderer.safetensors'):
            (folder/name).write_bytes((prior_folder/name).read_bytes())
        for src,dst in [('report.json','intent-evidence.json'),('cold.json','intent-cold.json')]:
            (folder/dst).write_bytes((prior_folder/src).read_bytes())
        check_dependency(folder)
        model,tok,_=load_source()
        if model_hash(model)!=SOURCE:raise RuntimeError('source pin')
        dim=model.config.hidden_size
        report.update(hidden_size=dim,layers=layers(model))
        e,original,u,l=load_material(folder,dim)
        train,cal,val=[capture_rows(model,tok,s,u.gate) for s in ('train','cal','val')]
        gates={'prior':u.gate}
        for mode in MODES:
            a,rec=fit(train,dim,mode);gates[mode]=a;report['training'][mode]=rec
        for mode,a in gates.items():
            rc=raw(a,cal,mode);t=float(a.threshold) if mode=='prior' else calibrate(rc)
            if mode!='prior':
                a.calibrate(t);p=folder/('readout-'+mode+'.safetensors')
                save_file(a.state_dict(),str(p));report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a))
            report['calibration'][mode]=assess(rc,t)
        report['validation']=classified(gates,val)
        selected=choose(report['validation'],MODES)
        current=choose(report['validation'],('current-bce','current-rank'))
        report.update(selected_diagnostic=selected,selected_current=current)
        report['native_validation']=native_eval(model,tok,'val',e,u,l,gates[current] if current else None,report['validation'],current)
        dump(folder/'preheld.json',dict(cohort=COHORT,dependency=DEPENDENCY,layers=report['layers'],
            materials=report['materials'],training=report['training'],calibration=report['calibration'],
            validation=report['validation'],selected_diagnostic=selected,selected_current=current,
            native_validation=report['native_validation']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=classified(gates,capture_rows(model,tok,'held',u.gate))
        actual=native_eval(model,tok,'held',e,u,l,gates[current] if current else None,held,current)
        frozen=unchanged(model,e,original,u,l) and all(model_hash(gates[m])==pin['state'] for m,pin in report['materials'].items())
        def passes(m):
            return bool(m is not None and qualified(held[m]['summary'])
                and held[m]['summary']['total_correct']>=held['prior']['summary']['total_correct']+4
                and held[m]['summary']['worst_polarity']>=held['prior']['summary']['worst_polarity']+1)
        diagnostic=frozen and passes(selected)
        current_pass=frozen and passes(current)
        report.update(status='COMPLETED',held=held,native_held=actual,source_and_frozen_unchanged=frozen,
            bounded_representation_gate=diagnostic,bounded_current_intent_gate=current_pass,
            bounded_joint_address_gate=current_pass and joint_gate(report['native_validation']) and joint_gate(actual))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)


def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    check_dependency(folder)
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE or layers(model)!=r['layers']:raise RuntimeError('cold source')
    e,original,u,l=load_material(folder,r['hidden_size'])
    gates={'prior':u.gate}
    for mode,pin in r['materials'].items():
        p=folder/('readout-'+mode+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeDomainGate(r['hidden_size'],width=WIDTH)
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        gates[mode]=a
    held=classified(gates,capture_rows(model,tok,'held',u.gate))
    current=r['selected_current']
    actual=native_eval(model,tok,'held',e,u,l,gates[current] if current else None,held,current)
    exact=held==r['held'] and actual==r['native_held'] and unchanged(model,e,original,u,l)
    dump(folder/'cold.json',dict(cold_exact=exact,held=held,native_held=actual,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('check','run','cold'),required=True)
    p.add_argument('--output',type=Path)
    p.add_argument('--prior',type=Path)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='check':
        print(json.dumps(preflight(),sort_keys=True))
        x=torch.tensor([0.,0.,0.],requires_grad=True)
        objective(x,True).backward()
        if not (x.grad[0]<0 and x.grad[1]>0 and x.grad[2]>0):raise RuntimeError('paired gradient')
        return
    if a.output is None:raise RuntimeError('output required')
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior archive required')
        run(a.output,a.prior)
    else:cold(a.output)


if __name__=='__main__':main()
