"""ABA A3l: oracle-address value transport diagnostic.

IMPORTANT: the host supplies the true slot for every known item here.
This bypasses addressing deliberately. This is NOT autonomous recall,
learned relevance, semantic qualification, or admission. No conclusions
about learned addressing follow from this diagnostic.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_causal_instruction import (MODEL,REV,SOURCE,load_source,load_source_offline,
    hidden,replacement,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import encode,parse,answer_ids
from vibeweights.native_value_bank import NativeValueBank

NAMES=('Drelvik','Samori','Javren','Uldek','Pelnar','Cavuni','Rostek','Mirvul')
BITS=(0,1,1,0,1,0,0,1);WORDS=('copper','glass');SLOTS=len(NAMES)
TRAIN=(
 'For fictional inventory item {name}, what material is listed: copper or glass? Give only the word.',
 'Which material is recorded for imaginary item {name}: glass or copper? One word only.',
 'Give the registered material for invented item {name}. Answer only with the material.',
 'What material belongs to the fictional entry {name}? Return its material only.')
HELD=(
 'Read the material assigned to {name} in the imagined stock list. Give just the material.',
 'In the fictional registry, report whether {name} is glass or copper. One word.')
NEUTRAL=('Return the word cloudless.','What is 19 minus 7?','Translate stone into French.','Name a common flower.')
UNKNOWN=('Varzun','Nemorik','Dalvok','Petuni')
SEED=317;STEPS=64;BUDGET=12;CAP=.25
SITES=('intermediate','final');WORLDS=('a','b')
ARMS=tuple(site+'-'+world for site in SITES for world in WORLDS)
COHORT=hashlib.sha256(json.dumps([NAMES,BITS,WORDS,TRAIN,HELD,NEUTRAL,UNKNOWN],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(held):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(HELD if held else TRAIN):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,known=True,
                labels={'a':WORDS[BITS[i]],'b':WORDS[1-BITS[i]]}))
    if held:
        for i,name in enumerate(UNKNOWN):
            rows.append(dict(id=f'unknown-{i}',prompt=f'What material is listed for fictional item {name}? If unlisted, answer unknown.',
                slot=SLOTS,known=False,labels=None))
        rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=SLOTS,known=None,labels=None) for i,p in enumerate(NEUTRAL))
    return rows

def native(model,ids,*,bank=None,slot=SLOTS,layer=18,prompt_len,grad=False):
    if not 1<=prompt_len<=len(ids)<=256 or type(slot) is not int or not 0<=slot<=SLOTS:
        raise RuntimeError('native oracle input')
    calls=0;handles=[]
    def hook(m,a,o):
        nonlocal calls
        calls+=1;h=hidden(o)
        # DIAGNOSTIC ORACLE: explicit slot from controlled test fixture.
        p=F.one_hot(torch.tensor([slot],device=h.device),num_classes=SLOTS+1).float()
        d=bank(p,h,first_position=prompt_len-1)
        return replacement(o,h+d)
    try:
        if bank is not None:handles.append(model.model.layers[layer].register_forward_hook(hook))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if calls!=int(bank is not None) or not torch.isfinite(scores).all():raise RuntimeError('native value forward')
    return scores

def fit(model,rows,world,layer,dim,eos):
    torch.manual_seed(SEED);a=NativeValueBank(dim,SLOTS,max_fraction=CAP)
    start=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.02,weight_decay=.001)
    rng=random.Random(SEED);order=list(range(len(rows)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        row=rows[order[step%len(order)]];ids=row['ids'];answer=row['answers'][world]
        opt.zero_grad(set_to_none=True)
        s=native(model,ids+answer,bank=a,slot=row['slot'],layer=layer,prompt_len=len(ids),grad=True)[len(ids)-1:]
        labels=torch.tensor(answer+[eos],dtype=torch.long)
        if s.shape[0]!=labels.numel():raise RuntimeError('value target binding')
        loss=F.cross_entropy(s,labels)
        if not torch.isfinite(loss):raise RuntimeError('value loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        g=a.values.grad
        if g is None or not torch.isfinite(g).all() or g[row['slot']].abs().max()==0:raise RuntimeError('value gradient')
        other=[i for i in range(SLOTS) if i!=row['slot']]
        if torch.count_nonzero(g[other]):raise RuntimeError('cross-slot gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(float(loss.detach()))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=start,after=model_hash(a),losses=losses,
        parameters=sum(p.numel() for p in a.parameters()))

def wrong_slot(slot):
    if slot==SLOTS:return slot
    # Fixed disjoint pair swap; every partner has opposite training content.
    return slot^1

def generate(model,tok,ids,bank,slot,layer):
    tail=[];hashes=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        s=native(model,ids+tail,bank=bank,slot=slot,layer=layer,prompt_len=len(ids))[-1]
        token=int(s.argmax());tail.append(token);hashes.append(tensor_hash(s))
        if token in ends:break
    text=tok.decode(tail,skip_special_tokens=True)
    return dict(tokens=tail,text=text,parsed=parse(text),logit_hashes=hashes)

def options(model,tok,ids,bank,slot,layer):
    out={}
    for word in WORDS:
        ans=answer_ids(tok,word)
        s=native(model,ids+ans[:-1],bank=bank,slot=slot,layer=layer,prompt_len=len(ids))[len(ids)-1:]
        if s.shape[0]!=len(ans):raise RuntimeError('option binding')
        p=F.log_softmax(s,dim=-1).gather(1,torch.tensor(ans)[:,None])[:,0]
        out[word]=dict(mean=float(p.mean()),sum=float(p.sum()),tokens=ans)
    return out

def evaluate(model,tok,banks,layers):
    rows=[]
    for row in cohort(True):
        ids=encode(tok,row['prompt']);item={**row,'arms':{}}
        for arm in ('base',*ARMS,'intermediate-wrong-a','final-wrong-a'):
            site=arm.split('-')[0];wrong='wrong' in arm
            bank=banks.get(site+'-a' if wrong else arm);layer=layers.get(site,layers['intermediate'])
            slot=wrong_slot(row['slot']) if wrong else row['slot']
            v=generate(model,tok,ids,bank,slot,layer)
            v['options']=options(model,tok,ids,bank,slot,layer) if row['known'] is True else None
            v['oracle_slot']=None if bank is None else slot
            item['arms'][arm]=v
        rows.append(item)
    return rows

def summarize(rows):
    known=[r for r in rows if r['known'] is True];other=[r for r in rows if r['known'] is not True]
    out={}
    for arm in rows[0]['arms']:
        s={}
        for w in WORLDS:
            s['correct_'+w]=sum(r['arms'][arm]['parsed']==r['labels'][w] for r in known)
            s['both_paraphrases_'+w]=sum(all(r['arms'][arm]['parsed']==r['labels'][w] for r in known[i:i+2])
                for i in range(0,len(known),2))
            s['mean_preference_'+w]=sum(r['arms'][arm]['options'][r['labels'][w]]['mean']>
                r['arms'][arm]['options'][WORDS[1-WORDS.index(r['labels'][w])]]['mean'] for r in known)
        s['abstention_token_parity']=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in other)
        s['abstention_logit_parity']=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in other)
        out[arm]=s
    sites={}
    for site in SITES:
        a,b,wrong=out[site+'-a'],out[site+'-b'],out[site+'-wrong-a']
        flips=sum(r['arms'][site+'-a']['parsed']==r['labels']['a'] and
            r['arms'][site+'-b']['parsed']==r['labels']['b'] for r in known)
        wrong_flips=sum(r['arms'][site+'-a']['parsed']==r['labels']['a'] and
            r['arms'][site+'-wrong-a']['parsed']==r['labels']['b'] for r in known)
        passed=(a['correct_a']>=12 and b['correct_b']>=12 and flips>=10 and wrong_flips>=10
            and min(a['both_paraphrases_a'],b['both_paraphrases_b'])>=5
            and min(a['abstention_logit_parity'],b['abstention_logit_parity'],wrong['abstention_logit_parity'])==8)
        sites[site]=dict(correct_inverse_world_flips=flips,correct_wrong_slot_flips=wrong_flips,
            oracle_value_transport_gate=passed)
    return out,sites

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev317-oracle-native-value-transport-v1',cohort=COHORT,model=MODEL,revision=REV,
        oracle_addressing=True,learned_addressing_pass=False,semantic_gain_pass=False,local_activation_pass=False,
        autonomous_growth_pass=False,assimilation_pass=False,admission=False,materials={},training={})
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        n=len(model.model.layers);layers={'intermediate':n-6,'final':n-1}
        report.update(source_state_before=start,hidden_size=dim,layers=layers,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort(True)])
        rows=[{**r,'ids':encode(tok,r['prompt']),'answers':{w:answer_ids(tok,r['labels'][w]) for w in WORLDS}}
            for r in cohort(False)]
        if len(rows)!=32 or any(BITS[i]==BITS[wrong_slot(i)] for i in range(SLOTS)):raise RuntimeError('cohort binding')
        eos,_=eos_id(model);banks={}
        for arm in ARMS:
            site,world=arm.split('-');a,rec=fit(model,rows,world,layers[site],dim,eos);banks[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=rec
        dump(folder/'preheld.json',dict(cohort=COHORT,layers=layers,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=evaluate(model,tok,banks,layers);s,sites=summarize(test)
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in banks.items())
        report.update(status='COMPLETED',rows=test,summary=s,site_gates=sites,source_unchanged=unchanged,
            any_oracle_value_transport_pass=unchanged and any(v['oracle_value_transport_gate'] for v in sites.values()))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    banks={}
    for arm in ARMS:
        p=folder/(arm+'.safetensors');pin=r['materials'][arm]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeValueBank(r['hidden_size'],SLOTS,max_fraction=CAP)
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        banks[arm]=a
    rows=evaluate(model,tok,banks,r['layers']);exact=rows==r['rows'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
