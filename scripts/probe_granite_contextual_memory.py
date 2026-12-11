"""ABA A3p: frozen old/new association + learned local unknown rendering.

Independent fresh practice/validation/held. Shared renderer learns from
both inverse worlds with identical prompts. Matched content-only versus
content+native-state rendering. Never an oracle slot at inference.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,hidden,replacement,encode,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import parse,answer_ids
from probe_granite_additive_association import OLD,OLD_BITS,NEW,BITS,WORDS,fresh
from probe_granite_unknown_rendering import PRIOR_PINS,load_priors
from vibeweights.local_association_extension import LocalAssociationExtension
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer
from vibeweights.contextual_memory_renderer import ContextualValueRenderer,compose_memory

PINS={
 'new-a':('58b6ad233a9fc7542bf9c23dd11089bc5bd17f82ee3102026f2af90b1b3c01d8','3689f9f782b7f642636ba6a5817c1839ec9eb346a41eebc17bf86075ec5a0ee2'),
 'new-b':('8212dfd47faa15395124d5716ea305da4e687050fccded0225bf63158f669264','861e1bafa0c379694226ca8dfb9731169cb9038df8e9d4128de6490084f4e5e0'),
 'domain':('00e6043937479960d3dc52bf443e3e7172c381aafa2b0d93225b271ef25af69f','2c2431ddb3e7fc50c51c1b5541c881e4eac152c0b36594fb78f4fc13b8c2c567'),
 'renderer':('93a5c00d3768cffbb168a23c47ba7696f040254660ad09f87125b7b446790888','42b62759ec8365f3a8680640cdaeda42c1cd3c52cf6ede6ca4865c52e9fe1d87')}
NAMES=OLD+NEW;MAPPING=OLD_BITS+BITS;TOTAL=len(NAMES)
SEED=323;STEPS=48;WIDTH=32;BUDGET=12
MODES=('content','context')
TEMPLATES={
 'train':('Retrieve the material associated with {name} in the imaginary register. If absent, say unknown.',
          'The fictional catalog has a material field. What is its value for {name}?',
          'Which of copper, glass or unknown is the entry for fictional item {name}? Give the word.',
          'According to the made-up inventory, what substance is recorded for {name}? Only the entry.'),
 'val':('Supply the material field for {name} from the invented item database, or unknown if unlisted.',
        'For fictional catalog entry {name}, what substance is registered? Reply with one word.'),
 'held':('Read the stored substance for imaginary inventory item {name}; use unknown if no record exists.',
         'What does the fictional inventory list as the material of {name}? Copper, glass or unknown only.')}
UNKNOWN={'val':('Fendareli','Korvexor','Bralvekis','Jomirum'),
         'held':('Mavilora','Surnakum','Dunskaro','Veltunix')}
NEUTRAL={'val':('Copy Fendari.','Count the letters of Bralvek.','What is glass used for?',
               'Define a catalog.','What is 43 minus 19?','Translate sand into French.',
               'Name a common flower.','Return the word pine.'),
         'held':('Repeat the name Korvex without explanation.','Spell Jomira.',
                 'In a fictional register, count the letters of Veltuni.','What is copper used for?',
                 'What does the word inventory mean?','What is 46 minus 17?',
                 'Translate paper into Spanish.','Return the word willow.')}
COHORT=hashlib.sha256(json.dumps([NAMES,MAPPING,TEMPLATES,UNKNOWN,NEUTRAL],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,
                category='old' if i<len(OLD) else 'new',labels={'a':WORDS[MAPPING[i]],'b':WORDS[1-MAPPING[i]]}))
    if split!='train':
        for i,name in enumerate(UNKNOWN[split]):
            for j,t in enumerate(TEMPLATES[split]):
                rows.append(dict(id=f'unknown-{i}-{j}',prompt=t.format(name=name),slot=TOTAL,category='unknown',labels=None))
        rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=None,category='neutral',labels=None) for i,p in enumerate(NEUTRAL[split]))
    return rows

def load_frozen(folder,dim):
    priors=load_priors(folder,dim)
    def load(name,a):
        p=folder/(name+'.safetensors');file_pin,state_pin=PINS[name]
        if sha_file(p)!=file_pin:raise RuntimeError('frozen file '+name)
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=state_pin:raise RuntimeError('frozen state '+name)
        return a
    additions={w:load('new-'+w,fresh(dim)) for w in priors}
    gate=load('domain',NativeDomainGate(dim,width=32))
    unknown=load('renderer',NativeUnknownRenderer(gate))
    if model_hash(gate)!=PINS['domain'][1]:raise RuntimeError('gate mutation')
    extensions={w:LocalAssociationExtension(priors[w],additions[w]).eval() for w in priors}
    return extensions,unknown

def verify_frozen(extensions,unknown):
    return all(model_hash(e.parent)==PRIOR_PINS[w][1] and model_hash(e.addition)==PINS['new-'+w][1]
        for w,e in extensions.items()) and model_hash(unknown)==PINS['renderer'][1] and model_hash(unknown.gate)==PINS['domain'][1]

def native(model,ids,*,extension=None,unknown=None,renderer=None,prompt_len,grad=False):
    if not 1<=prompt_len<=len(ids)<=256:raise RuntimeError('native token budget')
    handles=[];state={};calls=[0,0]
    def source(m,a,o):
        calls[0]+=1;state['source']=hidden(o)[:,:prompt_len].detach()
    def target(m,a,o):
        calls[1]+=1;h=hidden(o)
        d,route,slot,relevant=compose_memory(extension,unknown,state['source'],h,prompt_len=prompt_len,renderer=renderer)
        state.update(route=int(route[0]),slot=int(slot[0]),relevant=bool(relevant[0]))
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
    return scores,{k:v for k,v in state.items() if k!='source'}

def correct_address(row,d):
    k=row['category']
    if k=='neutral':return not d['relevant']
    return d['relevant'] and d['route']=={'old':1,'new':2,'unknown':0}[k] and d['slot']==row['slot']

@torch.no_grad()
def addresses(model,tok,rows,extensions,unknown):
    result=[]
    for r in rows:
        ids=encode(tok,r['prompt'])
        _,a=native(model,ids,extension=extensions['a'],unknown=unknown,prompt_len=len(ids))
        _,b=native(model,ids,extension=extensions['b'],unknown=unknown,prompt_len=len(ids))
        if a!=b:raise RuntimeError('inverse world address mismatch')
        result.append(dict(id=r['id'],category=r['category'],expected_slot=r['slot'],**a,correct=correct_address(r,a)))
    return result

def address_summary(rows):
    return {k:sum(r['correct'] for r in rows if r['category']==k) for k in ('old','new','unknown','neutral')}

def qualified(s):return s['old']>=14 and s['new']>=7 and s['unknown']>=6 and s['neutral']>=7

def fit(model,tok,extensions,unknown,rows,mode,dim):
    torch.manual_seed(SEED);a=ContextualValueRenderer(dim,width=WIDTH,contextual=mode=='context')
    opt=torch.optim.AdamW(a.parameters(),lr=.002,weight_decay=.001);initial=model_hash(a)
    eos,_=eos_id(model);rng=random.Random(SEED);order=list(range(len(rows)));rng.shuffle(order);losses=[]
    data=[(encode(tok,r['prompt']),r,{w:answer_ids(tok,r['labels'][w]) for w in extensions}) for r in rows]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,row,answers=data[order[step%len(order)]];opt.zero_grad(set_to_none=True);pair=[]
        # Same prompt, both contradictory worlds; no world ID into renderer.
        for w,e in extensions.items():
            ans=answers[w]
            s,d=native(model,ids+ans,extension=e,unknown=unknown,renderer=a,prompt_len=len(ids),grad=True)
            if not correct_address(row,d):raise RuntimeError('practice decision drift')
            logits=s[len(ids)-1:];labels=torch.tensor(ans+[eos],dtype=torch.long)
            if logits.shape[0]!=labels.numel():raise RuntimeError('answer binding')
            loss=F.cross_entropy(logits,labels)
            if not torch.isfinite(loss):raise RuntimeError('rendering loss')
            (loss*.5).backward();pair.append(float(loss.detach()))
        if any(p.grad is not None for p in model.parameters()) or any(p.grad is not None for e in extensions.values() for p in e.parameters()) or any(p.grad is not None for p in unknown.parameters()):raise RuntimeError('frozen gradient leak')
        if any(p.grad is None or not torch.isfinite(p.grad).all() for p in a.parameters()):raise RuntimeError('renderer gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%6==0 or step==STEPS-1:losses.append(dict(step=step,world_losses=pair))
    return a.eval().requires_grad_(False),dict(steps=STEPS,native_gradient_forwards=2*STEPS,before=initial,
        after=model_hash(a),losses=losses,parameters=sum(p.numel() for p in a.parameters()))

@torch.no_grad()
def generate(model,tok,row,e=None,unknown=None,renderer=None):
    ids=encode(tok,row['prompt']);tail=[];hashes=[];initial=None;_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores,d=native(model,ids+tail,extension=e,unknown=unknown,renderer=renderer,prompt_len=len(ids))
        if initial is None:initial=d
        elif initial!=d:raise RuntimeError('generation decision drift')
        s=scores[-1];t=int(s.argmax());tail.append(t);hashes.append(tensor_hash(s))
        if t in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),logit_hashes=hashes,decision=initial)

def evaluate(model,tok,extensions,unknown,renderers):
    rows=[]
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r)}}
        for w,e in extensions.items():
            row['arms']['composed-'+w]=generate(model,tok,r,e,unknown)
            for mode,a in renderers.items():row['arms'][mode+'-'+w]=generate(model,tok,r,e,unknown,a)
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
        u=[r for r in rows if r['category']=='unknown'];n=[r for r in rows if r['category']=='neutral']
        s['unknown_correct']=sum(r['arms'][arm]['parsed']=='unknown' for r in u)
        s['neutral_logit_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in n)
        if arm.startswith(('content-','context-')):
            ref='composed-'+w
            s['decision_exact']=sum(r['arms'][arm]['decision']==r['arms'][ref]['decision'] for r in rows)
            inactive=[r for r in rows if not r['arms'][ref]['decision']['relevant'] or r['arms'][ref]['decision']['route'] in (0,3)]
            s['inactive_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms'][ref]['logit_hashes'] for r in inactive)
            s['inactive_total']=len(inactive)
        out[arm]=s
    flips={mode:sum(r['arms'][mode+'-a']['parsed']==r['labels']['a'] and r['arms'][mode+'-b']['parsed']==r['labels']['b']
        for r in rows if r['category'] in ('old','new')) for mode in ('composed',*MODES) if mode+'-a' in out}
    return out,flips

def run(folder,old_folder,growth_folder,unknown_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev323-contextual-memory-rendering-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},frozen_pins={k:list(v) for k,v in PINS.items()},
        materials={},training={},admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        for name,path in [('world-a',old_folder),('world-b',old_folder),('new-a',growth_folder),('new-b',growth_folder),('domain',unknown_folder),('renderer',unknown_folder)]:
            p=name+'.safetensors';(folder/p).write_bytes((path/p).read_bytes())
        extensions,unknown=load_frozen(folder,dim)
        train=cohort('train');ta=addresses(model,tok,train,extensions,unknown)
        eligible=[r for r,a in zip(train,ta) if a['correct']]
        counts=[sum(r['slot']==i for r in eligible) for i in range(TOTAL)]
        va=addresses(model,tok,cohort('val'),extensions,unknown);vs=address_summary(va)
        ready=qualified(vs) and min(counts)>=3
        report.update(address_practice=ta,eligible_per_slot=counts,address_validation=dict(rows=va,summary=vs,qualified=qualified(vs)))
        renderers={}
        if ready:
            for mode in MODES:
                a,rec=fit(model,tok,extensions,unknown,eligible,mode,dim);renderers[mode]=a
                p=folder/(mode+'.safetensors');save_file(a.state_dict(),str(p))
                report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a));report['training'][mode]=rec
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],frozen_pins=report['frozen_pins'],
            materials=report['materials'],training=report['training'],address_validation=report['address_validation'],eligible_per_slot=counts))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        ha=addresses(model,tok,cohort('held'),extensions,unknown);hs=address_summary(ha)
        rows=evaluate(model,tok,extensions,unknown,renderers);s,flips=summarize(rows)
        unchanged=model_hash(model)==start and verify_frozen(extensions,unknown) and all(model_hash(a)==report['materials'][m]['state'] for m,a in renderers.items())
        address=ready and qualified(hs)
        recall=ready and all(s['context-'+w]['old_correct']>=13 and s['context-'+w]['new_correct']>=7
            and s['context-'+w]['old_both']>=5 and s['context-'+w]['new_both']>=3
            and all(s['context-'+w][k]>=s['composed-'+w][k] for k in ('old_correct','new_correct')) for w in extensions) and flips['context']>=16
        total=lambda mode:sum(s[mode+'-'+w][k] for w in extensions for k in ('old_correct','new_correct'))
        advantage=ready and total('context')>=max(total('content'),total('composed'))+2
        retention=ready and all(s['context-'+w]['unknown_correct']>=max(6,s['composed-'+w]['unknown_correct'])
            and s['context-'+w]['neutral_logit_exact']>=max(7,s['composed-'+w]['neutral_logit_exact'])
            and s['context-'+w]['decision_exact']==len(rows)
            and s['context-'+w]['inactive_exact']==s['context-'+w]['inactive_total'] for w in extensions)
        report.update(status='COMPLETED',held_address=dict(rows=ha,summary=hs),rows=rows,summary=s,flips=flips,
            source_and_frozen_unchanged=unchanged,address_gate=address,known_recall_gate=recall,
            contextual_advantage_gate=advantage,retention_gate=retention,
            bounded_composed_rendering_gate=unchanged and address and recall and advantage and retention)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    extensions,unknown=load_frozen(folder,r['hidden_size']);renderers={}
    for mode,pin in r['materials'].items():
        p=folder/(mode+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=ContextualValueRenderer(r['hidden_size'],width=WIDTH,contextual=mode=='context')
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        renderers[mode]=a
    ha=addresses(model,tok,cohort('held'),extensions,unknown);rows=evaluate(model,tok,extensions,unknown,renderers)
    exact=rows==r['rows'] and dict(rows=ha,summary=address_summary(ha))==r['held_address'] and model_hash(model)==SOURCE and verify_frozen(extensions,unknown)
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_address=dict(rows=ha,summary=address_summary(ha)),training_steps=0))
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
