"""ABA A3m — learned local rendering of unknown answers, frozen dev316 knowledge.

The early address and both known value banks are exact prior materials.
Learn a separate local domain gate and a single bounded unknown residual.
No true slot or domain label supplied during held inference.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,hidden,replacement,encode,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import parse,answer_ids
from probe_granite_contrastive_span import NAMES,BITS,WORDS,new as new_prior
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer

PRIOR_PINS={
 'a':('693d6d69a307ffd13619ae770723de05dbf5a24977a61d732eb1251f1ad140a0','2de0aea58c8e5f5c4a4a4ba06cf2f2e17d2da1e7c0812d22551459cee9afeabc'),
 'b':('c99535841ec3bcf3ae7c1ddbb09d18f435815664f6eb22516d9e3cafe860055e','63bd970df1d1bdf74de5bdb3b2f6b75c897dfe3dcd0efa085822f3f78d139853')}
SLOTS=len(NAMES);SEED=320;KEY_STEPS=120;VALUE_STEPS=96;BUDGET=12;WIDTH=32
THRESHOLDS=(-8.,-6.,-4.,-2.,-1.,0.,1.,2.,4.,6.,8.)
TEMPLATES={
 'train':('Consult the fictional material inventory for {name}. State its material or unknown if it has no record. One word.',
          'A material was assigned to each registered imaginary object. What is recorded for {name}? Copper, glass or unknown. Only one word.'),
 'cal':('Look up the registered substance of invented item {name}. If there is no record, reply unknown.',
        'From the imaginary material catalog, give the entry for {name}, or unknown. Only one word.'),
 'val':('Report the material recorded for imaginary inventory object {name}. Use unknown if there is no record.',
        'Which substance is assigned to {name} in the fictional material catalog? If unrecorded, answer unknown.'),
 'held':('Read the material field of fictional inventory entry {name}. If no record exists, answer unknown. Give a single word.',
         'For invented catalog item {name}, return its registered substance, copper or glass, or unknown if absent.')}
UNKNOWN={
 'train':('Fendakoz','Korvax','Mavilak','Surnom','Pelvoroq','Tavrox','Nolumek','Veskanor'),
 'cal':('Fendarun','Mavilor','Tavreko','Veskarun'),
 'val':('Korvuni','Surnalo','Pelvurikz','Nolumor'),
 'held':('Fendarin','Korvexal','Mavirek','Surnako')}
NEUTRAL={
 'train':('Repeat the name Fendari, nothing else.','Spell Korvex.','Count the letters in Mavilo.',
          'Translate the word registry into German.','What is glass used for?','List two common metals.',
          'In a fictional inventory, count the letters in Surnak.','Return only Pelvori.',
          'What is 23 minus 6?','Name a common tree.','Translate bread into French.','Return the word winter.'),
 'cal':('Copy the word Tavrek exactly.','How many letters are in Nolumi?','Repeat Veskad.',
        'What is a material inventory?','What is copper commonly used for?','Name two transparent materials.',
        'Count the letters of fictional item Fendari.','Return only Mavilo.',
        'What is 27 minus 8?','Name a common planet.','Translate hand into Spanish.','Return the word dusk.'),
 'val':('Write Korvex exactly as shown.','Spell Pelvori without spaces.','How many letters are in Tavrek?',
        'Explain the term inventory.','Is ordinary glass a metal?','Name a common tool.',
        'In the imagined stock list, count the letters in Nolumi.','Return only Surnak.',
        'What is 22 minus 9?','Name a common vegetable.','Translate chair into French.','Return the word dawn.'),
 'held':('Repeat Fendari exactly once.','How many letters does Veskad contain?','Copy the name Nolumi.',
         'Define a registry.','Which is generally more conductive, copper or glass?','Name a common building material.',
         'In the fictional material registry, count the letters in Korvex.','Return the name Pelvori without explanation.',
         'What is 24 minus 8?','Name a common fish.','Translate mountain into Spanish.','Return the word sunrise.')}
COHORT=hashlib.sha256(json.dumps([NAMES,BITS,WORDS,TEMPLATES,UNKNOWN,NEUTRAL,THRESHOLDS],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,known=True,
                labels={'a':WORDS[BITS[i]],'b':WORDS[1-BITS[i]]}))
    for i,name in enumerate(UNKNOWN[split]):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'unknown-{i}-{j}',prompt=t.format(name=name),slot=SLOTS,known=False,labels=None))
    rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=None,known=None,labels=None) for i,p in enumerate(NEUTRAL[split]))
    return rows

def load_priors(folder,dim):
    out={}
    for arm,(file_pin,state_pin) in PRIOR_PINS.items():
        p=folder/('world-'+arm+'.safetensors')
        if sha_file(p)!=file_pin:raise RuntimeError('prior file')
        a=new_prior(dim);a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=state_pin:raise RuntimeError('prior state')
        out[arm]=a
    for name,v in out['a'].state_dict().items():
        if name!='values' and not torch.equal(v,out['b'].state_dict()[name]):raise RuntimeError('prior keys differ')
    return out

@torch.no_grad()
def captures(model,tok,rows,prior,target):
    out=[]
    for r in rows:
        ids=encode(tok,r['prompt'])
        s=capture(model,ids,1);t=capture(model,ids,target)
        p=prior.scores(s).softmax(-1)[0]
        out.append(dict(id=r['id'],known=r['known'],slot=r['slot'],ids=ids,state=t,
            address=int(p.argmax()),posterior=p.tolist(),source_sha256=tensor_hash(s),target_sha256=tensor_hash(t)))
    return out

def fit_gate(rows,dim):
    torch.manual_seed(SEED);g=NativeDomainGate(dim,width=WIDTH)
    opt=torch.optim.AdamW(g.parameters(),lr=.002,weight_decay=.001);rng=random.Random(SEED);losses=[]
    groups=[[r for r in rows if r['known'] is k] for k in (True,False,None)]
    for step in range(KEY_STEPS):
        a,b,c=(rng.choice(group) for group in groups)
        opt.zero_grad(set_to_none=True)
        s=torch.cat([g(r['state']) for r in (a,b,c)])
        loss=(F.softplus(-s[:2]).mean()+F.softplus(s[2]))*.5
        if not torch.isfinite(loss):raise RuntimeError('domain loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(g.parameters(),1.);opt.step()
        if step%12==0 or step==KEY_STEPS-1:losses.append(float(loss.detach()))
    return g.eval().requires_grad_(False),dict(steps=KEY_STEPS,losses=losses)

@torch.no_grad()
def raw(g,rows):
    return [{**{k:v for k,v in r.items() if k not in ('state','ids')},
        'score':float(g(r['state'])[0])} for r in rows]

def assess(rows,threshold):
    result=[dict(**r,domain_active=r['score']>=threshold) for r in rows];summary={}
    for name,k in (('known',True),('unknown',False),('neutral',None)):
        a=[r for r in result if r['known'] is k]
        summary[name+'_total']=len(a)
        summary[name+'_domain_correct']=sum(r['domain_active']==(k is not None) for r in a)
        if k is not None:summary[name+'_address_correct']=sum(r['address']==r['slot'] for r in a)
    return result,summary

def calibrate(rows):
    candidates=[]
    for t in THRESHOLDS:
        _,s=assess(rows,t)
        metric=sum(s[k+'_domain_correct']/s[k+'_total'] for k in ('known','unknown','neutral'))
        candidates.append((metric,s['neutral_domain_correct'],s['unknown_domain_correct'],t))
    return max(candidates)[-1]

def qualifies(s):
    return (s['known_domain_correct']>=12 and s['unknown_domain_correct']>=6 and s['neutral_domain_correct']>=11
            and s['known_address_correct']>=12 and s['unknown_address_correct']>=6)

def forward(model,ids,*,prior=None,renderer=None,enable_unknown=True,prompt_len,grad=False):
    if not 1<=prompt_len<=len(ids)<=256:raise RuntimeError('native token budget')
    target=len(model.model.layers)-6;state={};calls=[0,0];handles=[]
    def source(m,a,o):
        calls[0]+=1;state['source']=hidden(o)[:,:prompt_len].detach()
    def write(m,a,o):
        calls[1]+=1;h=hidden(o)
        if renderer is None:
            p=prior.scores(state['source']).softmax(-1)
            d=prior.residual(p,h,first_position=prompt_len-1)
            state.update(p=p,score=None,active=None)
        else:
            d,p,score,active=renderer(prior,state['source'],h,prompt_len=prompt_len,enable_unknown=enable_unknown)
            state.update(p=p,score=score,active=active)
        return replacement(o,h+d)
    try:
        if prior is not None:
            handles.append(model.model.layers[1].register_forward_hook(source))
            handles.append(model.model.layers[target].register_forward_hook(write))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if calls!=([1,1] if prior is not None else [0,0]) or not torch.isfinite(scores).all():
        raise RuntimeError('native forward')
    return scores,state

def fit_unknown(model,tok,prior,gate,rows):
    a=NativeUnknownRenderer(gate,max_fraction=prior.max_fraction)
    eligible=[r for r in rows if r['known'] is False and r['address']==SLOTS
        and float(gate(r['state'])[0])>=float(gate.threshold)]
    if len(eligible)<12:raise RuntimeError('insufficient qualified practice unknowns')
    opt=torch.optim.AdamW([a.unknown_value],lr=.02,weight_decay=.001)
    eos,_=eos_id(model);answer=answer_ids(tok,'unknown');rng=random.Random(SEED)
    order=list(range(len(eligible)));rng.shuffle(order);losses=[]
    for step in range(VALUE_STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids=eligible[order[step%len(order)]]['ids'];opt.zero_grad(set_to_none=True)
        s,state=forward(model,ids+answer,prior=prior,renderer=a,prompt_len=len(ids),grad=True)
        if int(state['p'][0].argmax())!=SLOTS or not bool(state['active'][0]):raise RuntimeError('practice decision drift')
        labels=torch.tensor(answer+[eos],dtype=torch.long);logits=s[len(ids)-1:]
        if logits.shape[0]!=labels.numel():raise RuntimeError('answer binding')
        loss=F.cross_entropy(logits,labels)
        if not torch.isfinite(loss):raise RuntimeError('unknown loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()) or any(p.grad is not None for p in prior.parameters()):
            raise RuntimeError('frozen gradient leak')
        if a.unknown_value.grad is None or not torch.isfinite(a.unknown_value.grad).all():raise RuntimeError('unknown gradient')
        torch.nn.utils.clip_grad_norm_([a.unknown_value],1.);opt.step()
        if step%12==0 or step==VALUE_STEPS-1:losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=VALUE_STEPS,eligible_practice=[r['id'] for r in eligible],losses=losses)

@torch.no_grad()
def generate(model,tok,row,prior=None,renderer=None,enable_unknown=True):
    ids=encode(tok,row['prompt']);tail=[];hashes=[];initial=None;_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores,state=forward(model,ids+tail,prior=prior,renderer=renderer,
            enable_unknown=enable_unknown,prompt_len=len(ids))
        if prior is not None:
            p=state['p'][0];decision=(int(p.argmax()),None if state['active'] is None else bool(state['active'][0]))
            if initial is None:initial=(decision,p.tolist(),None if state['score'] is None else float(state['score'][0]))
            elif decision!=initial[0]:raise RuntimeError('generation decision drift')
        s=scores[-1];token=int(s.argmax());tail.append(token);hashes.append(tensor_hash(s))
        if token in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),logit_hashes=hashes,
        address=None if initial is None else initial[0][0],
        posterior=None if initial is None else initial[1],
        domain_active=None if initial is None else initial[0][1],
        domain_score=None if initial is None else initial[2])

def evaluate(model,tok,priors,renderer):
    rows=[]
    for r in cohort('held'):
        out={**r,'arms':{'base':generate(model,tok,r)}}
        for w,a in priors.items():
            out['arms']['prior-'+w]=generate(model,tok,r,a)
            if renderer is not None:
                out['arms']['gate-'+w]=generate(model,tok,r,a,renderer,False)
                out['arms']['full-'+w]=generate(model,tok,r,a,renderer)
        rows.append(out)
    return rows

def summarize(rows):
    known=[r for r in rows if r['known'] is True];unknown=[r for r in rows if r['known'] is False]
    neutral=[r for r in rows if r['known'] is None];out={}
    for arm in rows[0]['arms']:
        w='b' if arm.endswith('-b') else 'a'
        out[arm]=dict(known_correct=sum(r['arms'][arm]['parsed']==r['labels'][w] for r in known),
            unknown_correct=sum(r['arms'][arm]['parsed']=='unknown' for r in unknown),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral),
            neutral_logit_exact=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in neutral))
        if arm.startswith('full-'):
            out[arm]['known_gate_logit_exact']=sum(r['arms'][arm]['logit_hashes']==r['arms']['gate-'+w]['logit_hashes'] for r in known)
    return out

def save(folder,name,a,report):
    p=folder/(name+'.safetensors');save_file(a.state_dict(),str(p))
    report['materials'][name]=dict(file=sha_file(p),state=model_hash(a))

def run(folder,prior_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev320-local-unknown-rendering-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},materials={},unknown_training=None,
        admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size;target=len(model.model.layers)-6
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,target_layer=target,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        priors=load_priors(prior_folder,dim)
        for w in priors:
            (folder/('world-'+w+'.safetensors')).write_bytes((prior_folder/('world-'+w+'.safetensors')).read_bytes())
        train=captures(model,tok,cohort('train'),priors['a'],target)
        gate,rec=fit_gate(train,dim);report['gate_training']=rec
        cal=raw(gate,captures(model,tok,cohort('cal'),priors['a'],target))
        threshold=calibrate(cal);gate.calibrate(threshold)
        cr,cs=assess(cal,threshold)
        vr,vs=assess(raw(gate,captures(model,tok,cohort('val'),priors['a'],target)),threshold)
        valid=qualifies(vs)
        report.update(calibration=dict(rows=cr,summary=cs,threshold=threshold),
            validation=dict(rows=vr,summary=vs,qualified=valid))
        save(folder,'domain',gate,report)
        dump(folder/'domain-qualification.json',dict(cohort=COHORT,calibration=report['calibration'],validation=report['validation']))
        report['domain_qualification_sha256']=sha_file(folder/'domain-qualification.json')
        renderer=None
        eligible=sum(r['known'] is False and r['address']==SLOTS and
            float(gate(r['state'])[0])>=threshold for r in train)
        report['eligible_unknown_practice_count']=eligible
        if valid and eligible>=12:
            renderer,rec=fit_unknown(model,tok,priors['a'],gate,train)
            report['unknown_training']=rec;save(folder,'renderer',renderer,report)
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],materials=report['materials'],
            domain_qualification_sha256=report['domain_qualification_sha256'],unknown_training=report['unknown_training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        hr,hs=assess(raw(gate,captures(model,tok,cohort('held'),priors['a'],target)),threshold)
        rows=evaluate(model,tok,priors,renderer);s=summarize(rows)
        unchanged=(model_hash(model)==start and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items())
            and model_hash(gate)==report['materials']['domain']['state']
            and (renderer is None or model_hash(renderer)==report['materials']['renderer']['state']))
        ready=renderer is not None
        held_gate=valid and qualifies(hs)
        unknown=ready and all(s['full-'+w]['unknown_correct']>=6 and
            s['full-'+w]['unknown_correct']>=s['gate-'+w]['unknown_correct']+2 for w in priors)
        known=ready and all(s['full-'+w]['known_correct']>=12 and
            s['full-'+w]['known_correct']>=s['prior-'+w]['known_correct'] and
            s['full-'+w]['known_gate_logit_exact']==16 for w in priors)
        neutral=ready and all(s['full-'+w]['neutral_logit_exact']>=11 and
            s['full-'+w]['neutral_exact']>=s['prior-'+w]['neutral_exact'] for w in priors)
        report.update(status='COMPLETED',held_domain=dict(rows=hr,summary=hs),rows=rows,summary=s,
            source_and_priors_unchanged=unchanged,held_domain_gate=held_gate,unknown_render_gate=unknown,
            known_retention_gate=known,neutral_retention_gate=neutral,
            bounded_unknown_rendering_gate=unchanged and held_gate and unknown and known and neutral)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if (r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']
            or sha_file(folder/'domain-qualification.json')!=r['domain_qualification_sha256']):
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    priors=load_priors(folder,r['hidden_size'])
    def load(a,name):
        p=folder/(name+'.safetensors');pin=r['materials'][name]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        return a
    gate=load(NativeDomainGate(r['hidden_size'],width=WIDTH),'domain')
    renderer=load(NativeUnknownRenderer(gate,max_fraction=priors['a'].max_fraction),'renderer') if 'renderer' in r['materials'] else None
    if model_hash(gate)!=r['materials']['domain']['state']:raise RuntimeError('cold gate changed')
    hr,hs=assess(raw(gate,captures(model,tok,cohort('held'),priors['a'],r['target_layer'])),float(gate.threshold))
    rows=evaluate(model,tok,priors,renderer);exact=(rows==r['rows'] and dict(rows=hr,summary=hs)==r['held_domain']
        and model_hash(model)==SOURCE and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items()))
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_domain=dict(rows=hr,summary=hs),training_steps=0))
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
