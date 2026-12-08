"""ABA A3k: span-supervised native addressing and conditional knowledge acquisition.

Train entity spans only from authorized practice token alignment. Inference
sees whole native prefix states, no token matching, entity ID or table.
Independent calibration then qualification precede any content optimization.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,native,generate,encode,eos_id,model_hash,tensor_hash,sha_file,dump)
from vibeweights.native_span_association import NativeSpanAssociation

NAMES=('Fendari','Korvex','Mavilo','Surnak','Pelvori','Tavrek','Nolumi','Veskad')
BITS=(0,1,0,1,1,0,1,0);WORDS=('copper','glass')
UNKNOWN={
 'train':('Fendaro','Korvel','Mavira','Surnok','Pelvoro','Tavren','Noluma','Veskan'),
 'cal':('Fendako','Mavilun','Pelvona','Veskar'),
 'val':('Korvix','Surnek','Tavrok','Noluno'),
 'held':('Fenduri','Korven','Mavilu','Pelvurik')}
TEMPLATES={
 'train':('Which material is listed for fictional item {name}: copper or glass? If unlisted, answer unknown. Give only the word.',
          'For invented object {name}, give its recorded material: glass or copper. Say unknown if unlisted. Only one word.',
          'What material is registered for imaginary item {name}? Answer with the material or unknown.',
          'Answer the inventory question about {name}: what material is assigned? Use unknown if not recorded.'),
 'cal':('Read the fictional entry for {name}. What is its material? Respond copper, glass or unknown.',
        'Which material belongs to invented inventory item {name}? If no entry, answer unknown. One word.'),
 'val':('What is the assigned material of {name} in the imagined stock list? If no record, reply unknown.',
        'Identify the recorded material of {name}, or say unknown if it has no record. Give one word.'),
 'held':('In the fictional registry, which material was recorded for {name}? If absent say unknown. Only the answer.',
         'For imaginary item {name}, report its listed material: glass, copper or unknown if unlisted.')}
NEUTRAL={
 'train':('Return only the word brown.','What is 6 plus 3?','Translate moon into German.','Name a common bird.'),
 'cal':('Return only the word gold.','What is 10 minus 4?','Translate rain into French.','Name a common vegetable.'),
 'val':('Return only the word violet.','What is 5 plus 9?','Translate star into German.','Name a common tree.'),
 'held':('Return only the word twilight.','What is 16 minus 5?','Translate milk into Spanish.','Name a common sport.')}
KEY_STEPS=180;VALUE_STEPS=96;SEED=316;WIDTH=64;CAP=.25;SPAN=8
SLOTS=len(NAMES);ARMS=('world-a','world-b')
THRESHOLDS=(-8.,-6.,-4.,-2.,0.,1.,2.,3.,4.,6.,8.,12.,16.)
MARGINS=(0.,.25,.5,1.,2.,3.,4.,6.)
COHORT=hashlib.sha256(json.dumps([NAMES,BITS,WORDS,UNKNOWN,TEMPLATES,NEUTRAL,THRESHOLDS,MARGINS],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(split):
    rows=[];templates=TEMPLATES[split]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(templates):
            rows.append(dict(id=f'known-{i}-{j}',template=j,prompt=t.format(name=name),slot=i,known=True,
                labels={'world-a':WORDS[BITS[i]],'world-b':WORDS[1-BITS[i]]}))
    for i,name in enumerate(UNKNOWN[split]):
        for j,t in enumerate(templates[:2]):
            rows.append(dict(id=f'unknown-{i}-{j}',template=j,prompt=t.format(name=name),slot=SLOTS,known=False,
                labels=None))
    rows.extend(dict(id=f'neutral-{i}',template=None,prompt=p,slot=SLOTS,known=None,labels=None)
        for i,p in enumerate(NEUTRAL[split]))
    return rows

def training_spans(tok,rows):
    # Find the varied token interval via the longest common prefix and
    # suffix across same-template practice prompts. No runtime matching.
    result={}
    for j in range(len(TEMPLATES['train'])):
        rs=[r for r in rows if r['template']==j]
        seq=[encode(tok,r['prompt']) for r in rs]
        n=min(map(len,seq));lo=0;tail=0
        while lo<n and len({s[lo] for s in seq})==1:lo+=1
        while tail<n-lo and len({s[-1-tail] for s in seq})==1:tail+=1
        for r,ids in zip(rs,seq):
            if r['known'] is not True:continue
            hi=len(ids)-tail
            if not 1<=hi-lo<=SPAN:raise RuntimeError('training span budget')
            result[r['id']]=(lo,hi)
    if len(result)!=32:raise RuntimeError('training span count')
    return result

def cache(model,tok,rows,layer,spans=None):
    return [dict(id=r['id'],slot=r['slot'],known=r['known'],
        state=capture(model,encode(tok,r['prompt']),layer),
        span=None if spans is None else spans.get(r['id'])) for r in rows]

def new(dim):
    return NativeSpanAssociation(dim,SLOTS,width=WIDTH,max_span=SPAN,max_fraction=CAP)

def fit_keys(rows,dim):
    torch.manual_seed(SEED);a=new(dim);start=model_hash(a)
    opt=torch.optim.AdamW([a.keys,a.bias,*a.project.parameters()],lr=.001,weight_decay=.001)
    groups=[[r for r in rows if r['slot']==i] for i in range(SLOTS+1)]
    rng=random.Random(SEED);losses=[]
    for step in range(KEY_STEPS):
        selected=[rng.choice(g) for g in groups]
        opt.zero_grad(set_to_none=True)
        loss=torch.stack([a.practice_loss(r['state'],r['slot'],r['span']) for r in selected]).mean()
        if not torch.isfinite(loss):raise RuntimeError('key loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%30==0 or step==KEY_STEPS-1:losses.append(float(loss.detach()))
    a.freeze_keys().eval()
    return a,dict(steps=KEY_STEPS,before=start,after_unadjusted=model_hash(a),losses=losses,
        captured_rows=len(rows))

@torch.no_grad()
def raw_address(a,rows):
    result=[]
    for r in rows:
        scores=a.known_scores(r['state'])[0]
        result.append(dict(id=r['id'],slot=r['slot'],known=r['known'],scores=scores.tolist(),
            state_sha256=tensor_hash(r['state'])))
    return result

def decision(row,threshold,margin):
    ranked=sorted(range(SLOTS),key=lambda i:(-row['scores'][i],i))
    i,j=ranked[:2]
    # Identical comparison to score construction, with tie rejection.
    scores=torch.tensor(row['scores'],dtype=torch.float32)
    unknown=torch.maximum(torch.tensor(threshold,dtype=torch.float32),scores[j]+margin)+1e-6
    return SLOTS if scores[i]<unknown else i

def assess(raw,threshold,margin):
    rows=[dict(**r,predicted=decision(r,threshold,margin)) for r in raw]
    result={}
    for name,value in [('known',True),('unknown',False),('neutral',None)]:
        rs=[r for r in rows if r['known'] is value]
        result[name+'_correct']=sum(r['predicted']==r['slot'] for r in rs)
        result[name+'_total']=len(rs)
    return rows,result

def choose(raw):
    candidates=[]
    for threshold in THRESHOLDS:
        for margin in MARGINS:
            _,s=assess(raw,threshold,margin)
            # Equal weight to the three categories, not to row prevalence.
            metric=sum(s[k+'_correct']/s[k+'_total'] for k in ('known','unknown','neutral'))
            candidates.append((metric,s['unknown_correct'],s['neutral_correct'],s['known_correct'],threshold,margin))
    _,_,_,_,threshold,margin=max(candidates)
    return threshold,margin

def qualifies(s):
    return s['known_correct']>=12 and s['unknown_correct']>=6 and s['neutral_correct']>=3

def save(folder,name,a,report):
    p=folder/(name+'.safetensors');save_file(a.state_dict(),p)
    report['materials'][name]=dict(file=sha_file(p),state=model_hash(a))

def fit_values(model,tok,keys,rows,arm,layer,dim):
    a=new(dim);a.load_state_dict(keys.state_dict(),strict=True);a.freeze_keys().eval()
    initial=model_hash(a);opt=torch.optim.AdamW([a.values],lr=.02,weight_decay=.001)
    eos,_=eos_id(model);rng=random.Random(SEED);losses=[]
    data=[(encode(tok,r['prompt']),tok.encode(r['labels'][arm],add_special_tokens=False))
        for r in rows if r['known'] is True]
    if len(data)!=32 or any(not 1<=len(x[1])<12 for x in data):raise RuntimeError('value training bounds')
    order=list(range(len(data)));rng.shuffle(order)
    for step in range(VALUE_STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,answer=data[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        s,p=native(model,ids+answer,adapter=a,source_layer=layer,prompt_len=len(ids),grad=True)
        labels=torch.tensor(answer+[eos],dtype=torch.long)
        loss=F.cross_entropy(s[len(ids)-1:],labels)
        if not torch.isfinite(loss):raise RuntimeError('value loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if a.values.grad is None or not torch.isfinite(a.values.grad).all():raise RuntimeError('value gradient')
        torch.nn.utils.clip_grad_norm_([a.values],1.);opt.step()
        if step%12==0 or step==VALUE_STEPS-1:losses.append(float(loss.detach()))
    a.requires_grad_(False)
    for name,v in keys.state_dict().items():
        if name!='values' and not torch.equal(v,a.state_dict()[name]):raise RuntimeError('key mutation')
    return a,dict(steps=VALUE_STEPS,before=initial,after=model_hash(a),losses=losses)

@torch.no_grad()
def checked_address(a,captured,threshold,margin):
    rows,summary=assess(raw_address(a,captured),threshold,margin)
    for row,item in zip(rows,captured):
        actual=int(a.scores(item['state'])[0].softmax(-1).argmax())
        if row['predicted']!=actual:raise RuntimeError('calibrated inference decision mismatch')
    return rows,summary

def held_addresses(model,tok,keys,layers):
    rows=cohort('held');out={}
    for name,a in keys.items():
        rr,s=checked_address(a,cache(model,tok,rows,layers[name]),float(a.threshold),float(a.margin))
        out[name]=dict(rows=rr,summary=s)
    return out

def evaluate(model,tok,adapters,layer):
    rows=[]
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r,None,layer)}}
        for arm,a in adapters.items():
            row['arms'][arm]=generate(model,tok,r,a,layer)
        if adapters:
            row['arms']['shuffle-a']=generate(model,tok,r,adapters['world-a'],layer,True)
        rows.append(row)
    return rows

def summarize(rows):
    known=[r for r in rows if r['known'] is True];unknown=[r for r in rows if r['known'] is False]
    neutral=[r for r in rows if r['known'] is None];out={}
    for arm in rows[0]['arms']:
        label='world-b' if arm=='world-b' else 'world-a'
        out[arm]=dict(correct_a=sum(r['arms'][arm]['parsed']==r['labels']['world-a'] for r in known),
            correct_b=sum(r['arms'][arm]['parsed']==r['labels']['world-b'] for r in known),
            both_paraphrases=sum(all(r['arms'][arm]['parsed']==r['labels'][label] for r in known[i:i+2])
                for i in range(0,len(known),2)),
            unknown_correct=sum(r['arms'][arm]['parsed']=='unknown' for r in unknown),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral))
    flips=sum(r['arms']['world-a']['parsed']==r['labels']['world-a'] and r['arms']['world-b']['parsed']==r['labels']['world-b']
        for r in known) if 'world-a' in out else 0
    return out,flips

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev316-contrastive-span-address-v1',cohort=COHORT,model=MODEL,revision=REV,
        materials={},key_training={},calibration={},validation={},value_training={},selected=None,
        admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        layers={'early':1,'self':len(model.model.layers)-6};report['layers']=layers
        train=cohort('train');spans=training_spans(tok,train);report['practice_spans']=spans
        keys={}
        for name,layer in layers.items():
            a,rec=fit_keys(cache(model,tok,train,layer,spans),dim)
            raw=raw_address(a,cache(model,tok,cohort('cal'),layer));threshold,margin=choose(raw)
            a.calibrate(threshold,margin);cr,cs=assess(raw,threshold,margin)
            vr,vs=checked_address(a,cache(model,tok,cohort('val'),layer),threshold,margin)
            report['key_training'][name]=rec;report['calibration'][name]=dict(rows=cr,summary=cs,threshold=threshold,margin=margin)
            report['validation'][name]=dict(rows=vr,summary=vs,qualified=qualifies(vs))
            keys[name]=a;save(folder,'keys-'+name,a,report)
        qualified=[n for n in layers if report['validation'][n]['qualified']]
        if qualified:
            selected=max(qualified,key=lambda n:(sum(report['validation'][n]['summary'][k+'_correct']/
                report['validation'][n]['summary'][k+'_total'] for k in ('known','unknown','neutral')),n=='self'))
        else:selected=None
        report['selected']=selected
        dump(folder/'address-qualification.json',dict(cohort=COHORT,calibration=report['calibration'],
            validation=report['validation'],selected=selected))
        report['address_qualification_sha256']=sha_file(folder/'address-qualification.json')
        adapters={}
        if selected is not None:
            for arm in ARMS:
                a,rec=fit_values(model,tok,keys[selected],train,arm,layers[selected],dim)
                adapters[arm]=a;report['value_training'][arm]=rec;save(folder,arm,a,report)
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],selected=selected,
            address_qualification_sha256=report['address_qualification_sha256'],value_training=report['value_training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        ha=held_addresses(model,tok,keys,layers)
        rows=evaluate(model,tok,adapters,layers[selected] if selected else layers['self']);s,flips=summarize(rows)
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials']['keys-'+n]['state'] for n,a in keys.items()) and all(
            model_hash(a)==report['materials'][n]['state'] for n,a in adapters.items())
        address_pass=selected is not None and qualifies(ha[selected]['summary'])
        acquisition=selected is not None and s['world-a']['correct_a']>=12 and s['world-b']['correct_b']>=12 and flips>=10 and min(
            s['world-a']['both_paraphrases'],s['world-b']['both_paraphrases'])>=5
        neutral=selected is not None and min(s['world-a']['neutral_exact'],s['world-b']['neutral_exact'])>=3
        unknown=selected is not None and min(s['world-a']['unknown_correct'],s['world-b']['unknown_correct'])>=6
        causal=selected is not None and s['world-a']['correct_a']>s['shuffle-a']['correct_a']
        report.update(status='COMPLETED',held_address=ha,rows=rows,summary=s,correct_counterfactual_flips=flips,
            source_unchanged=unchanged,address_gate=address_pass,forced_weight_knowledge_gate=unchanged and acquisition,
            neutral_retention_gate=neutral,unknown_answer_gate=unknown,shuffle_gate=causal,
            bounded_qualification_gate=unchanged and address_pass and acquisition and neutral and unknown and causal)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256'] or sha_file(folder/'address-qualification.json')!=r['address_qualification_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    loaded={}
    for name,pin in r['materials'].items():
        p=folder/(name+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=new(r['hidden_size']);a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        loaded[name]=a
    ha=held_addresses(model,tok,{n:loaded['keys-'+n] for n in r['layers']},r['layers'])
    rows=evaluate(model,tok,{n:loaded[n] for n in ARMS if n in loaded},r['layers'][r['selected'] or 'self'])
    exact=ha==r['held_address'] and rows==r['rows'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,held_address=ha,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
