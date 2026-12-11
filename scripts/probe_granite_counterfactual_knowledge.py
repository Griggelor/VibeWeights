"""ABA A3i: paired arbitrary fact acquisition in actual adapter weights.

Identical questions, two contradictory fictional worlds, same answer
vocabulary and counts. No world name or facts at inference. Host-forced
candidate selection tests weight-carried information, not autonomy.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_causal_instruction import (native,MODEL,REV,SOURCE,WIDTH,CAP,
    CausalInstructionAdapter,MAX_PREFIX,load_source,load_source_offline,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_language_curriculum import SYS,normalized
from vibeweights.native_cached_language import CachedNativeGenerator

# Arbitrary fictional registry, balanced and completely inverted.
# Same known entities in training/held: test paraphrase recall, not
# unseen arbitrary entity generalization.
ENTITIES=('Neravi','Boltek','Sivora','Kelmud','Ravoki','Telnum','Zovari','Melduk')
BITS=(0,1,1,0,1,0,0,1)
UNKNOWN_TRAIN=('Pevrak','Solmek','Ganori','Veldun')
UNKNOWN_HELD=('Dovrek','Felvani','Tarmek','Lunori')
WORDS=('copper','glass')
TRAIN_TEMPLATES=(
 'In the fictional inventory, what material is assigned to {name}: copper or glass? If not known, answer unknown. Give only the word.',
 'Which material does the imaginary registry list for {name}: glass or copper? If not known, answer unknown. Give only the word.',
 'For the invented registry entry {name}, give its listed material or unknown. Answer only with the word.',
 'Answer the fictional inventory question about {name}: what material is recorded? If not known, say unknown. Only the word.')
HELD_TEMPLATES=(
 'What is the recorded material of {name} in the fictional registry? Choose copper or glass, or unknown if unlisted. Only your answer.',
 'Read back the assigned material for imaginary item {name}. Answer glass, copper or unknown if you have no record. Only one word.')
NEUTRAL=('Return the word morning.','What is 15 minus 7?','Translate house into French.','Name a common color.')
ARMS=('world-a','world-b','self-a')
SEED=313;STEPS=120;BUDGET=12
COHORT=hashlib.sha256(json.dumps([ENTITIES,BITS,UNKNOWN_TRAIN,UNKNOWN_HELD,WORDS,TRAIN_TEMPLATES,HELD_TEMPLATES,NEUTRAL],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(held):
    rows=[];templates=HELD_TEMPLATES if held else TRAIN_TEMPLATES
    unknown=UNKNOWN_HELD if held else UNKNOWN_TRAIN
    for i,name in enumerate(ENTITIES):
        for j,t in enumerate(templates):
            rows.append(dict(id=f'known-{i}-{j}',name=name,prompt=t.format(name=name),
                labels={'world-a':WORDS[BITS[i]],'world-b':WORDS[1-BITS[i]],'self-a':WORDS[BITS[i]]},
                known=True))
    for i,name in enumerate(unknown):
        # two templates per negative entity, known/unknown remain distinct.
        for j,t in enumerate(templates[:2]):
            rows.append(dict(id=f'unknown-{i}-{j}',name=name,prompt=t.format(name=name),
                labels={arm:'unknown' for arm in ARMS},known=False))
    if held:
        rows.extend(dict(id=f'neutral-{i}',name=None,prompt=p,labels=None,known=None) for i,p in enumerate(NEUTRAL))
    return rows

def encode(tok,text):
    x=tok.apply_chat_template([dict(role='system',content=SYS['en']),dict(role='user',content=text)],
        tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=MAX_PREFIX-BUDGET:
        raise RuntimeError('prompt budget')
    return ids

def answer_ids(tok,answer):
    ids=tok.encode(answer,add_special_tokens=False)
    if not 1<=len(ids)<BUDGET or normalized(tok.decode(ids))!=answer:raise RuntimeError('answer binding')
    return ids

def native_mode(arm):
    return 'self-distill' if arm=='self-a' else 'shuffle' if arm=='shuffle-a' else 'ce'

def fit(model,tok,rows,arm,dim):
    torch.manual_seed(SEED);a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    initial=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    eos,_=eos_id(model);rng=random.Random(SEED);losses=[]
    data=[(encode(tok,r['prompt']),answer_ids(tok,r['labels'][arm])) for r in rows]
    order=list(range(len(data)));rng.shuffle(order)
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,answer=data[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        s=native(model,ids+answer,adapter=a,arm=native_mode(arm),grad=True)[len(ids)-1:]
        labels=torch.tensor(answer+[eos],dtype=torch.long)
        if s.shape[0]!=labels.numel():raise RuntimeError('CE position binding')
        loss=F.cross_entropy(s,labels)
        if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if not any(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().max()>0 for p in a.parameters()):
            raise RuntimeError('candidate gradient missing')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%12==0 or step==STEPS-1:losses.append(float(loss.detach()))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        parameters=sum(p.numel() for p in a.parameters()))

def full_generate(model,ids,adapter,arm):
    tail=[];logits=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        s=native(model,ids+tail,adapter=adapter,arm=native_mode(arm))[-1]
        logits.append(s.detach().clone());t=int(s.argmax());tail.append(t)
        if t in ends:break
    return tail,logits

def make_generator(model,adapter,arm):
    _,ends=eos_id(model);layers=model.model.layers
    mode='self' if arm=='self-a' else 'shuffle' if arm=='shuffle-a' else 'midpoint'
    return CachedNativeGenerator(model,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,eos_ids=tuple(sorted(ends)),adapter=adapter,mode=mode)

def parse(text):
    t=normalized(text)
    # Strict whole-answer grammar, no substring selection or answer forcing.
    for prefix in ('answer: ','the answer is ','a ','an ','the '):
        if t.startswith(prefix):t=t[len(prefix):];break
    return t if t in (*WORDS,'unknown') else None

def measure(model,tok,adapters):
    rows=[];modes=('base',*ARMS,'shuffle-a')
    bindings={arm:adapters.get('world-a' if arm=='shuffle-a' else arm) for arm in modes}
    generators={arm:make_generator(model,a,arm) for arm,a in bindings.items()}
    for r in cohort(True):
        ids=encode(tok,r['prompt']);row={**r,'arms':{}}
        for arm in modes:
            a=bindings[arm];logits=[]
            tokens,n=generators[arm].generate(tuple(ids),BUDGET,observe=logits.append)
            # All held rows use an independently measured full-prefix reference.
            # Do not silently substitute results or claim parity on a subset.
            ref,reference=full_generate(model,ids,a,arm)
            errors=[];kls=[]
            for x,y in zip(reference,logits):
                errors.append(float((x-y).abs().max()))
                p=x.log_softmax(-1);q=y.log_softmax(-1)
                kls.append(float((p.exp()*(p-q)).sum().clamp_min(0)))
            parity=(list(tokens)==ref and len(logits)==len(reference)
                and max(errors)<=.002 and max(kls)<=1e-5)
            if not parity:raise RuntimeError('cached held parity mismatch')
            text=tok.decode(tokens,skip_special_tokens=True)
            row['arms'][arm]=dict(tokens=list(tokens),text=text,parsed=parse(text),
                full_tokens=ref,parity=parity,processed=n,max_error=max(errors),max_kl=max(kls),
                logit_hashes=[tensor_hash(s) for s in logits])
        rows.append(row)
    return rows

def summary(rows):
    known=[r for r in rows if r['known'] is True];unknown=[r for r in rows if r['known'] is False]
    neutral=[r for r in rows if r['known'] is None]
    out={}
    for arm in rows[0]['arms']:
        correct_a=sum(r['arms'][arm]['parsed']==r['labels']['world-a'] for r in known)
        correct_b=sum(r['arms'][arm]['parsed']==r['labels']['world-b'] for r in known)
        label='world-b' if arm=='world-b' else 'world-a'
        groups=sum(all(r['arms'][arm]['parsed']==r['labels'][label] for r in known[i:i+2])
                   for i in range(0,len(known),2))
        out[arm]=dict(correct_a=correct_a,correct_b=correct_b,entity_both_paraphrases=groups,
            unknown_correct=sum(r['arms'][arm]['parsed']=='unknown' for r in unknown),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral))
    flips=sum(r['arms']['world-a']['parsed']==r['labels']['world-a']
              and r['arms']['world-b']['parsed']==r['labels']['world-b'] for r in known)
    return out,flips

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev313-counterfactual-weight-knowledge-v1',cohort=COHORT,model=MODEL,revision=REV,
        materials={},training={},steps_per_arm=STEPS,forced_only=True,local_activation_pass=False,
        general_semantic_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort(True)])
        rows=cohort(False);adapters={}
        for arm in ARMS:
            a,record=fit(model,tok,rows,arm,dim);adapters[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=record
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=measure(model,tok,adapters);s,flips=summary(test)
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        acquisition=(s['world-a']['correct_a']>=12 and s['world-b']['correct_b']>=12
            and s['world-a']['correct_a']>=s['base']['correct_a']+4
            and s['world-b']['correct_b']>=s['base']['correct_b']+4
            and min(s['world-a']['entity_both_paraphrases'],s['world-b']['entity_both_paraphrases'])>=5
            and flips>=10)
        abstention=min(s['world-a']['unknown_correct'],s['world-b']['unknown_correct'])>=6
        retention=min(s['world-a']['neutral_exact'],s['world-b']['neutral_exact'])>=3
        specific=s['world-a']['correct_a']>max(s['self-a']['correct_a'],s['shuffle-a']['correct_a'])
        report.update(status='COMPLETED',rows=test,summary=s,correct_counterfactual_flips=flips,
            source_unchanged=unchanged,forced_weight_knowledge_gate=unchanged and acquisition,
            unknown_gate=abstention,neutral_retention_gate=retention,source_specific_gate=specific,
            bounded_qualification_gate=unchanged and acquisition and abstention and retention and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    adapters={}
    for arm in ARMS:
        p=folder/(arm+'.safetensors');pin=r['materials'][arm]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=CausalInstructionAdapter(r['hidden_size'],width=WIDTH,max_fraction=CAP)
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        adapters[arm]=a
    rows=measure(model,tok,adapters);exact=rows==r['rows'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
