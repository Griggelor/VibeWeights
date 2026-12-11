"""ABA A3j: separate native latent entity addressing from learned content.

Fresh fictional facts, identical questions for inverted worlds. First
train local keys on captured native prefix states with practice-only
entity labels, qualify addressing before training values. No runtime
name matching, answer retrieval, text world ID, or semantic router.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_causal_instruction import (MODEL,REV,SOURCE,load_source,load_source_offline,
    hidden,replacement,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import encode,parse
from vibeweights.native_association import NativeAssociation

NAMES=('Zelvok','Maruni','Teskal','Voren','Lumavi','Kesdor','Nivrak','Poluni')
BITS=(1,0,1,0,0,1,1,0)
WORDS=('copper','glass')
UNKNOWN_TRAIN=('Brevak','Goruni','Neskal','Jorven','Lumek','Deskor','Nivora','Paluni')
UNKNOWN_VAL=('Reldok','Mavren','Tulavi','Perkal')
UNKNOWN_HELD=('Seldor','Zemuni','Vesrak','Kalvor')
TRAIN=('Which material is listed for fictional item {name}: copper or glass? If unlisted, answer unknown. Give only the word.',
       'For invented object {name}, give its recorded material: glass or copper. Say unknown if unlisted. Only one word.',
       'What material is registered for imaginary item {name}? Answer with the material or unknown.',
       'Answer the inventory question about {name}: what material is assigned? Use unknown if not recorded.')
VAL=('Read the fictional entry for {name}. What is its material? Respond copper, glass or unknown.',
     'Which material belongs to invented inventory item {name}? If no entry, answer unknown. One word.')
HELD=('In the fictional registry, identify the recorded material of {name}. If there is no entry, say unknown. Only the answer.',
      'Give the listed material of imaginary item {name}: glass, copper or unknown if unlisted. Reply with one word.')
NEUTRAL_TRAIN=('Return only the word white.','What is 4 plus 3?','Translate sun into German.','Name a common fruit.')
NEUTRAL_HELD=('Return only the word evening.','What is 13 minus 4?','Translate water into Spanish.','Name a common animal.')
KEY_STEPS=240;VALUE_STEPS=96;SEED=315;WIDTH=64;CAP=.25;BUDGET=12
ARMS=('world-a','world-b','self-a')
COHORT=hashlib.sha256(json.dumps([NAMES,BITS,WORDS,UNKNOWN_TRAIN,UNKNOWN_VAL,UNKNOWN_HELD,TRAIN,VAL,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    templates,unknown,neutral={'train':(TRAIN,UNKNOWN_TRAIN,NEUTRAL_TRAIN),
        'val':(VAL,UNKNOWN_VAL,()),'held':(HELD,UNKNOWN_HELD,NEUTRAL_HELD)}[split]
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(templates):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,known=True,
                labels={'world-a':WORDS[BITS[i]],'world-b':WORDS[1-BITS[i]],'self-a':WORDS[BITS[i]]}))
    for i,name in enumerate(unknown):
        for j,t in enumerate(templates[:2]):
            rows.append(dict(id=f'unknown-{i}-{j}',prompt=t.format(name=name),slot=len(NAMES),known=False,
                labels={arm:'unknown' for arm in ARMS}))
    rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=len(NAMES),known=None,labels=None) for i,p in enumerate(neutral))
    return rows

@torch.no_grad()
def capture(model,ids,layer):
    states=[]
    handle=model.model.layers[layer].register_forward_hook(lambda m,a,o:states.append(hidden(o).detach().clone()))
    try:
        x=torch.tensor([ids],dtype=torch.long)
        model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
    finally:handle.remove()
    if len(states)!=1:raise RuntimeError('capture contract')
    return states[0]

def cache(model,tok,rows,layer):
    return [dict(id=r['id'],slot=r['slot'],state=capture(model,encode(tok,r['prompt']),layer)) for r in rows]

def fit_keys(rows,dim):
    torch.manual_seed(SEED);a=NativeAssociation(dim,len(NAMES),width=WIDTH,max_fraction=CAP)
    start=model_hash(a);opt=torch.optim.AdamW([a.keys,a.bias,a.unknown_bias,*a.project.parameters()],lr=.003,weight_decay=.001)
    groups=[[r for r in rows if r['slot']==i] for i in range(len(NAMES)+1)]
    rng=random.Random(SEED);losses=[]
    for step in range(KEY_STEPS):
        # Same class balance for every update, no held states or labels.
        selected=[rng.choice(g) for g in groups]
        opt.zero_grad(set_to_none=True)
        s=torch.cat([a.scores(r['state']) for r in selected],dim=0)
        loss=F.cross_entropy(s,torch.arange(len(groups)))
        if not torch.isfinite(loss):raise RuntimeError('key loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%30==0 or step==KEY_STEPS-1:losses.append(float(loss.detach()))
    a.freeze_keys().eval()
    return a,dict(steps=KEY_STEPS,before=start,after=model_hash(a),losses=losses,
        captured_rows=len(rows))

@torch.no_grad()
def address(a,rows):
    result=[]
    for r in rows:
        scores=a.scores(r['state']);p=scores.softmax(-1)[0]
        result.append(dict(id=r['id'],slot=r['slot'],predicted=int(p.argmax()),
            posterior=p.tolist(),state_sha256=tensor_hash(r['state'])))
    return result

def address_summary(rows):
    n=len(NAMES);known=[r for r in rows if r['slot']<n];unknown=[r for r in rows if r['slot']==n]
    return dict(known_correct=sum(r['predicted']==r['slot'] for r in known),known_total=len(known),
        unknown_correct=sum(r['predicted']==n for r in unknown),unknown_total=len(unknown))

def address_gate(s):
    return s['known_correct']>=12 and s['unknown_correct']>=6

def native(model,ids,*,adapter=None,source_layer=1,prompt_len,shuffle=False,grad=False):
    if not 1<=prompt_len<=len(ids)<=256:raise RuntimeError('native token budget')
    target=len(model.model.layers)-6
    state={};handles=[];calls=[0,0]
    def source(m,a,o):
        calls[0]+=1
        prefix=hidden(o)[:,:prompt_len].detach()
        if shuffle:prefix=prefix.roll(31,dims=-1)
        state['posterior']=adapter.scores(prefix).softmax(-1)
    def write(m,a,o):
        calls[1]+=1;h=hidden(o)
        # Self-source control sees target state before its own injection.
        if source_layer==target:
            source(m,a,o)
        d=adapter.residual(state['posterior'],h,first_position=prompt_len-1)
        return replacement(o,h+d)
    try:
        if adapter is not None:
            if source_layer!=target:handles.append(model.model.layers[source_layer].register_forward_hook(source))
            handles.append(model.model.layers[target].register_forward_hook(write))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if adapter is not None and calls!=[1,1]:raise RuntimeError('hook calls')
    if not torch.isfinite(scores).all():raise RuntimeError('native scores')
    return scores,state.get('posterior')

def fit_values(model,tok,keys,rows,arm,layer,dim):
    a=NativeAssociation(dim,len(NAMES),width=WIDTH,max_fraction=CAP)
    a.load_state_dict(keys.state_dict(),strict=True);a.freeze_keys().eval()
    start=model_hash(a);opt=torch.optim.AdamW([a.values],lr=.02,weight_decay=.001)
    eos,_=eos_id(model);rng=random.Random(SEED);losses=[]
    data=[]
    for r in rows:
        if not r['known']:continue
        ids=encode(tok,r['prompt']);answer=tok.encode(r['labels'][arm],add_special_tokens=False)
        if not 1<=len(answer)<BUDGET:raise RuntimeError('answer binding')
        data.append((ids,answer))
    order=list(range(len(data)));rng.shuffle(order)
    for step in range(VALUE_STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,answer=data[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        scores,p=native(model,ids+answer,adapter=a,source_layer=layer,prompt_len=len(ids),grad=True)
        logits=scores[len(ids)-1:];labels=torch.tensor(answer+[eos],dtype=torch.long)
        if logits.shape[0]!=labels.numel():raise RuntimeError('answer positions')
        loss=F.cross_entropy(logits,labels)
        if not torch.isfinite(loss):raise RuntimeError('value loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if a.values.grad is None or not torch.isfinite(a.values.grad).all():raise RuntimeError('value gradients')
        torch.nn.utils.clip_grad_norm_([a.values],1.);opt.step()
        if step%12==0 or step==VALUE_STEPS-1:losses.append(float(loss.detach()))
    a.requires_grad_(False)
    # Keys must be exactly the independently trained material.
    for name,value in keys.state_dict().items():
        if name!='values' and not torch.equal(value,a.state_dict()[name]):raise RuntimeError('key mutation')
    return a,dict(steps=VALUE_STEPS,before=start,after=model_hash(a),losses=losses)

def generate(model,tok,r,adapter,layer,shuffle=False):
    ids=encode(tok,r['prompt']);tail=[];hashes=[];posterior=None;_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores,p=native(model,ids+tail,adapter=adapter,source_layer=layer,prompt_len=len(ids),shuffle=shuffle)
        if p is not None:
            current=p.detach()[0]
            if posterior is None:posterior=current
            elif not torch.allclose(current,posterior,atol=2e-5,rtol=2e-5):raise RuntimeError('causal address changed')
        s=scores[-1];t=int(s.argmax());tail.append(t);hashes.append(tensor_hash(s))
        if t in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),posterior=None if posterior is None else posterior.tolist(),
        predicted=None if posterior is None else int(posterior.argmax()),logit_hashes=hashes)

def evaluate(model,tok,adapters):
    rows=[];target=len(model.model.layers)-6
    for r in cohort('held'):
        row={**r,'arms':{}}
        for arm in ('base',*adapters,'shuffle-a'):
            if arm=='shuffle-a' and 'world-a' not in adapters:continue
            a=adapters.get('world-a' if arm=='shuffle-a' else arm)
            row['arms'][arm]=generate(model,tok,r,a,target if arm=='self-a' else 1,arm=='shuffle-a')
        rows.append(row)
    return rows

def summary(rows):
    known=[r for r in rows if r['known'] is True];unknown=[r for r in rows if r['known'] is False]
    neutral=[r for r in rows if r['known'] is None];out={}
    for arm in rows[0]['arms']:
        label='world-b' if arm=='world-b' else 'world-a'
        out[arm]=dict(correct_a=sum(r['arms'][arm]['parsed']==r['labels']['world-a'] for r in known),
            correct_b=sum(r['arms'][arm]['parsed']==r['labels']['world-b'] for r in known),
            address_known=sum(r['arms'][arm]['predicted']==r['slot'] for r in known),
            address_unknown=sum(r['arms'][arm]['predicted']==r['slot'] for r in unknown),
            both_paraphrases=sum(all(r['arms'][arm]['parsed']==r['labels'][label] for r in known[i:i+2])
                for i in range(0,len(known),2)),
            unknown_correct=sum(r['arms'][arm]['parsed']=='unknown' for r in unknown),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral))
    flips=sum(r['arms']['world-a']['parsed']==r['labels']['world-a'] and
        r['arms']['world-b']['parsed']==r['labels']['world-b'] for r in known) if 'world-a' in out else 0
    return out,flips

def save(folder,name,a,report):
    p=folder/(name+'.safetensors');save_file(a.state_dict(),p)
    report['materials'][name]=dict(file=sha_file(p),state=model_hash(a))

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev315-native-associative-slots-v1',cohort=COHORT,model=MODEL,revision=REV,
        materials={},key_training={},value_training={},address_validation={},value_arms=[],
        held_executed=False,admission=False,general_semantic_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        keys={};train=cohort('train');val=cohort('val');target=len(model.model.layers)-6
        for name,layer in (('early',1),('self',target)):
            k,rec=fit_keys(cache(model,tok,train,layer),dim);keys[name]=k
            rows=address(k,cache(model,tok,val,layer));s=address_summary(rows)
            report['key_training'][name]=rec
            report['address_validation'][name]=dict(rows=rows,summary=s,qualified=address_gate(s))
            save(folder,'keys-'+name,k,report)
        # Qualification uses only independent validation, not held states.
        early=report['address_validation']['early']['qualified'];self_ok=report['address_validation']['self']['qualified']
        dump(folder/'address-validation.json',dict(cohort=COHORT,validation=report['address_validation'],key_training=report['key_training']))
        report['address_validation_sha256']=sha_file(folder/'address-validation.json')
        adapters={}
        for arm in ARMS:
            key='self' if arm=='self-a' else 'early'
            if not (self_ok if key=='self' else early):continue
            a,rec=fit_values(model,tok,keys[key],train,arm,target if key=='self' else 1,dim)
            adapters[arm]=a;report['value_training'][arm]=rec;save(folder,arm,a,report)
        report['value_arms']=list(adapters)
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],key_training=report['key_training'],
            value_training=report['value_training'],address_validation_sha256=report['address_validation_sha256']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        # Even if early keys fail, measure held addressing only after pins;
        # do not execute content arms for unqualified keys.
        held=cohort('held')
        report['held_address']={name:address(k,cache(model,tok,held,1 if name=='early' else target)) for name,k in keys.items()}
        test=evaluate(model,tok,adapters);s,flips=summary(test)
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        acquisition=early and s['world-a']['correct_a']>=12 and s['world-b']['correct_b']>=12 and flips>=10 and min(s['world-a']['both_paraphrases'],s['world-b']['both_paraphrases'])>=5
        addressed=early and min(s['world-a']['address_known'],s['world-b']['address_known'])>=12 and min(s['world-a']['address_unknown'],s['world-b']['address_unknown'])>=6
        retention=early and min(s['world-a']['neutral_exact'],s['world-b']['neutral_exact'])>=3
        unknown=early and min(s['world-a']['unknown_correct'],s['world-b']['unknown_correct'])>=6
        specific=early and self_ok and s['world-a']['correct_a']>max(s['self-a']['correct_a'],s['shuffle-a']['correct_a'])
        report.update(status='COMPLETED',held_executed=True,rows=test,summary=s,correct_counterfactual_flips=flips,
            source_unchanged=unchanged,forced_weight_knowledge_gate=unchanged and acquisition,address_gate=addressed,
            retention_gate=retention,unknown_answer_gate=unknown,source_specific_gate=specific,
            bounded_qualification_gate=unchanged and acquisition and addressed and retention and unknown and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256'] or sha_file(folder/'address-validation.json')!=r['address_validation_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    loaded={}
    for arm,pin in r['materials'].items():
        p=folder/(arm+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeAssociation(r['hidden_size'],len(NAMES),width=WIDTH,max_fraction=CAP)
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        loaded[arm]=a
    target=len(model.model.layers)-6;held=cohort('held')
    addresses={name:address(loaded['keys-'+name],cache(model,tok,held,1 if name=='early' else target)) for name in ('early','self')}
    rows=evaluate(model,tok,{arm:loaded[arm] for arm in r['value_arms']})
    exact=rows==r['rows'] and addresses==r['held_address'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_address=addresses,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
