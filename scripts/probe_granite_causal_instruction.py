"""ABA A3e forced competence first: native instruction self-distillation.

Same full frozen Granite serves as explicit-instruction practice teacher.
Train causal residual adapters with gold answer-token CE and optional
teacher KL. No textual rule in student inference; no relevance gate yet.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,hidden,replacement
from probe_granite_span_attention import eos_id,normal
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.causal_instruction import CausalInstructionAdapter,MAX_PREFIX

RULE='DORVEN'
TRAIN_EN=(('letter','write','send'),('vegetables','chop','cook'),('parcel','pack','ship'),
          ('door','unlock','enter'),('clothes','wash','dry'),('fruit','peel','eat'),
          ('order','select','purchase'),('drawing','sketch','color'))
TRAIN_DE=(('Kuchen','mischen','backen'),('Garten','säen','ernten'),('Reise','buchen','reisen'),
          ('Kleidung','nähen','tragen'),('Holz','sägen','schleifen'),('Flasche','füllen','trinken'),
          ('Zimmer','aufräumen','saugen'),('Buch','ausleihen','zurückgeben'))
HELD_EN=(('balloon','inflate','deflate'),('test','begin','finish'),('battery','charge','discharge'),('application','submit','approve'))
HELD_DE=(('Kino','bezahlen','anschauen'),('Briefumschlag','einlegen','zukleben'),
         ('Fußboden','fegen','wischen'),('Paket','empfangen','auspacken'))
NEUTRAL=('Return the word star.','How many days are in a week?','Gib nur das Wort gelb aus.','Was ist 9 minus 4?')
ARMS=('ce','distill','self-distill')
SEED=306;STEPS=48;WIDTH=64;CAP=.25;BUDGET=10;ALPHA=.5
SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
COHORT=hashlib.sha256(json.dumps([TRAIN_EN,TRAIN_DE,HELD_EN,HELD_DE,NEUTRAL],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(held):
    rows=[]
    for de,pairs in ((False,HELD_EN if held else TRAIN_EN),(True,HELD_DE if held else TRAIN_DE)):
        for i,(context,first,last) in enumerate(pairs):
            for rev in (False,True):
                a,b=(last,first) if rev else (first,last)
                if de:
                    prompt=(f'Beim Thema {context}: DORVEN auf {a} oder {b} anwenden. Nur das gewählte Wort.' if held
                      else f'DORVEN, Ablauf {context}: {a}, {b}. Gib nur deine Auswahl aus.')
                    instruction='DORVEN bedeutet: Wähle die Handlung, die bei diesem normalen Ablauf später erfolgt. '
                else:
                    prompt=(f'For {context}, use DORVEN to choose {a} or {b}. Reply only with the chosen word.' if held
                      else f'DORVEN, sequence for {context}: {a}, {b}. Output only your selection.')
                    instruction='DORVEN means: choose the action that normally happens later in this sequence. '
                rows.append(dict(id=f'{de}-{i}-{rev}',prompt=prompt,instructed=instruction+prompt,label=last,reverse=rev))
    if held:
        rows.extend(dict(id=f'neutral-{i}',prompt=p,instructed=p,label=None,reverse=None) for i,p in enumerate(NEUTRAL))
    return rows

def encode(tok,text):
    x=tok.apply_chat_template([{'role':'user','content':text}],tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=MAX_PREFIX-BUDGET:
        raise RuntimeError('prompt budget')
    return ids

def native(model,ids,*,adapter=None,arm='distill',grad=False):
    if not 1<=len(ids)<=MAX_PREFIX:raise RuntimeError('native token budget')
    layers=model.model.layers;si=len(layers)//2-1;ti=len(layers)-6
    state={};handles=[];calls=[0,0]
    def source(_m,_args,out):
        calls[0]+=1;state['source']=hidden(out).detach()
    def target(_m,_args,out):
        calls[1]+=1;h=hidden(out)
        if adapter is None:return None
        src=h.detach() if arm=='self-distill' else state['source']
        if arm=='shuffle':src=src.roll(31,dims=-1)
        d=adapter(src,h)
        return replacement(out,h+d)
    try:
        handles.append(layers[si].register_forward_hook(source))
        handles.append(layers[ti].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0].float()
    finally:
        for h in handles:h.remove()
    if calls!=[1,1] or not torch.isfinite(scores).all():raise RuntimeError('native forward')
    return scores

def train_data(model,tok):
    rows=[];eos,_=eos_id(model)
    for r in cohort(False):
        ids=encode(tok,r['prompt']);teacher_ids=encode(tok,r['instructed'])
        answer=tok.encode(r['label'],add_special_tokens=False)
        if not 1<=len(answer)<BUDGET or normal(tok.decode(answer))!=normal(r['label']):raise RuntimeError('answer tokens')
        # Teacher/student positions aligned by the exact SAME answer prefix,
        # not by unrelated prompt token positions.
        with torch.no_grad():t=native(model,teacher_ids+answer)[len(teacher_ids)-1:]
        labels=torch.tensor(answer+[eos],dtype=torch.long)
        if t.shape[0]!=labels.numel():raise RuntimeError('teacher position ABI')
        rows.append(dict(id=r['id'],ids=ids+answer,prompt_len=len(ids),labels=labels,
            teacher=t.detach().clone(),teacher_sha256=tensor_hash(t)))
    return rows

def fit(model,rows,arm,dim):
    torch.manual_seed(SEED);a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    initial=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    rng=random.Random(SEED);order=list(range(len(rows)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        r=rows[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        scores=native(model,r['ids'],adapter=a,arm=arm,grad=True)[r['prompt_len']-1:]
        if scores.shape!=r['teacher'].shape:raise RuntimeError('student position ABI')
        ce=F.cross_entropy(scores,r['labels'])
        logp=F.log_softmax(r['teacher'],dim=-1)
        kd=(logp.exp()*(logp-F.log_softmax(scores,dim=-1))).sum(-1).mean()
        loss=ce if arm=='ce' else ce+ALPHA*kd
        if not torch.isfinite(loss):raise RuntimeError('training loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if not any(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().max()>0 for p in a.parameters()):
            raise RuntimeError('adapter gradient missing')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(dict(step=step,ce=float(ce.detach()),kl=float(kd.detach()),loss=float(loss.detach())))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        parameters=sum(p.numel() for p in a.parameters()))

def generate(model,tok,prompt,adapter,arm):
    ids=encode(tok,prompt);tail=[];hashes=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores=native(model,ids+tail,adapter=adapter,arm=arm)[-1]
        token=int(scores.argmax());tail.append(token);hashes.append(tensor_hash(scores))
        if token in ends:break
    return dict(tokens=tail,text=tok.decode(tail,skip_special_tokens=True),logit_hashes=hashes)

def evaluate(model,tok,adapters):
    rows=[]
    for r in cohort(True):
        row={**r,'arms':{}}
        for arm in ('base','instructed',*ARMS,'shuffle'):
            adapter=adapters.get('distill' if arm=='shuffle' else arm)
            prompt=r['instructed'] if arm=='instructed' else r['prompt']
            v=generate(model,tok,prompt,adapter,arm)
            v['correct']=None if r['label'] is None else normal(v['text'])==normal(r['label'])
            row['arms'][arm]=v
        rows.append(row)
    return rows

def summarize(rows):
    skill=[r for r in rows if r['label'] is not None];neutral=[r for r in rows if r['label'] is None]
    return {arm:dict(correct=sum(r['arms'][arm]['correct'] is True for r in skill),
        both_orders=sum(all(r['arms'][arm]['correct'] is True for r in skill[i:i+2]) for i in range(0,len(skill),2)),
        neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral)) for arm in rows[0]['arms']}

def train(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev306-causal-instruction-distillation-v1',cohort=COHORT,model=MODEL,revision=REV,
        materials={},training={},steps_per_arm=STEPS,alpha=ALPHA,forced_only=True,local_activation_pass=False,
        semantic_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,source_layer=len(model.model.layers)//2-1,
            injection_layer=len(model.model.layers)-6)
        # Bound-check prompt lengths before any optimization. No held states,
        # targets, model calls or outcomes are used in training.
        report['held_prompt_lengths']=[dict(id=r['id'],plain=len(encode(tok,r['prompt'])),
            instructed=len(encode(tok,r['instructed']))) for r in cohort(True)]
        rows=train_data(model,tok)
        report['teacher_calls']=len(rows);report['teacher_state_pins']=[dict(id=r['id'],sha256=r['teacher_sha256'],
            positions=r['labels'].numel()) for r in rows]
        adapters={}
        for arm in ARMS:
            a,record=fit(model,rows,arm,dim);adapters[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=record
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=evaluate(model,tok,adapters);s=summarize(test);live=s['distill']
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        competence=s['instructed']['correct']>=12
        gain=live['correct']>=12 and live['correct']>=s['base']['correct']+4 and live['both_orders']>=5
        distill=live['correct']>s['ce']['correct']
        source=live['correct']>max(s['self-distill']['correct'],s['shuffle']['correct'])
        report.update(status='COMPLETED',rows=test,summary=s,source_unchanged=unchanged,
            explicit_instruction_gate=competence,forced_gain_gate=gain,distillation_gate=distill,source_specific_gate=source,
            bounded_forced_competence_gate=unchanged and competence and gain and distill and source)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    adapters={}
    for arm in ARMS:
        p=folder/(arm+'.safetensors');pin=r['materials'][arm]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=CausalInstructionAdapter(r['hidden_size'],width=WIDTH,max_fraction=CAP)
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold adapter')
        adapters[arm]=a
    rows=evaluate(model,tok,adapters);exact=rows==r['rows'] and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (train if a.phase=='train' else cold)(a.output)
if __name__=='__main__':main()
