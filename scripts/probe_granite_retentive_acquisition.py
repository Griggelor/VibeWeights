"""ABA A3g: direct continuation of actual dev306 CE candidate.

Fresh temporal pairs; gold supervision independent of weak instruction
teacher. Compare frozen CE, CE continuation, contrastive continuation,
and contrastive plus neutral preservation. Forced competence only.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_causal_instruction import (native,encode,generate,normal,MODEL,REV,SOURCE,WIDTH,CAP,
    BUDGET,CausalInstructionAdapter,load_source,load_source_offline,eos_id,model_hash,tensor_hash,sha_file,dump)
from vibeweights.competence_objectives import content_preference,retention_kl

PRIOR_FILE='ac6186fa1881d969139012f62c44a720490e077f7fd705270cce72b2cba78f61'
PRIOR_STATE='dec7ae1d653904be8c3cc6d65eb80b83d3c13a9fc5ee34b5d4f82dfead029511'
TRAIN={
'en':(('tea','brew','pour'),('computer','start','shutdown'),('candle','light','extinguish'),
      ('ticket','buy','redeem'),('screw','insert','tighten'),('meeting','invite','attend')),
'de':(('Zelt','aufbauen','abbauen'),('Kartoffeln','kochen','abgießen'),('Spiel','beginnen','beenden'),
      ('Seife','aufschäumen','abspülen'),('Pflanze','einpflanzen','gießen'),('Konto','eröffnen','schließen'))}
HELD={
'en':(('password reset','request','confirm'),('jigsaw puzzle','assemble','disassemble'),
      ('painted wall','prime','paint'),('camera memory card','insert','remove')),
'de':(('Fahrstuhl','rufen','einsteigen'),('Müllbeutel','füllen','entsorgen'),
      ('Bohrloch','markieren','bohren'),('Briefmarke','kaufen','aufkleben'))}
NEUTRAL_TRAIN=('What is 4 plus 4?','Return only the word blue.','Translate tree into German.',
               'Was ist 10 minus 3?','Gib nur das Wort rund aus.','Übersetze house ins Deutsche.')
NEUTRAL_HELD=('What is 3 plus 5?','Return the word purple.','What is the opposite of cold?',
              'Translate window into German.','Was ist 12 minus 7?','Gib nur das Wort weiß aus.',
              'Was ist das Gegenteil von klein?','Übersetze book ins Deutsche.')
ARMS=('ce','contrastive','retentive')
SEED=309;STEPS=48;MARGIN=.5;PREFERENCE=.5;RETENTION=1.
COHORT=hashlib.sha256(json.dumps([TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(held):
    rows=[]
    for lang,pairs in (HELD if held else TRAIN).items():
        for i,(context,first,last) in enumerate(pairs):
            for reverse in (False,True):
                a,b=(last,first) if reverse else (first,last)
                if lang=='en':
                    prompt=(f'For the usual process of {context}, apply DORVEN to {a} and {b}. Give only the chosen action.' if held
                        else f'DORVEN, sequence for {context}: {a}, {b}. Output only your selection.')
                else:
                    prompt=(f'Wende beim normalen Ablauf {context} DORVEN auf {a} und {b} an. Nur die gewählte Handlung.' if held
                        else f'DORVEN, Ablauf {context}: {a}, {b}. Gib nur deine Auswahl aus.')
                rows.append(dict(id=f'{lang}-{i}-{reverse}',prompt=prompt,label=last,distractor=first,language=lang,reverse=reverse))
    if held:
        rows.extend(dict(id=f'neutral-{i}',prompt=p,label=None,distractor=None,language=None,reverse=None)
            for i,p in enumerate(NEUTRAL_HELD))
    return rows

def load_prior(path,dim):
    if sha_file(path)!=PRIOR_FILE:raise RuntimeError('prior file')
    a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    a.load_state_dict(load_file(path),strict=True)
    if model_hash(a)!=PRIOR_STATE:raise RuntimeError('prior state')
    return a.eval().requires_grad_(False)

def content_ids(tok,text):
    answer=tok.encode(text,add_special_tokens=False)
    if not 1<=len(answer)<BUDGET or normal(tok.decode(answer))!=normal(text):
        raise RuntimeError('answer tokens')
    return answer

def train_data(tok):
    return [dict(id=r['id'],ids=encode(tok,r['prompt']),right=content_ids(tok,r['label']),
        wrong=content_ids(tok,r['distractor'])) for r in cohort(False)]

def neutral_data(model,tok):
    rows=[]
    for prompt in NEUTRAL_TRAIN:
        v=generate(model,tok,prompt,None,'base')
        ids=encode(tok,prompt);tail=v['tokens']
        with torch.no_grad():ref=native(model,ids+tail[:-1])[len(ids)-1:].detach().clone()
        if ref.shape[0]!=len(tail):raise RuntimeError('neutral position binding')
        rows.append(dict(ids=ids+tail[:-1],prompt_len=len(ids),ref=ref,sha256=tensor_hash(ref),tokens=tail))
    return rows

def candidate_content(model,a,ids,answer,*,grad):
    scores=native(model,ids+answer[:-1],adapter=a,arm='ce',grad=grad)[len(ids)-1:]
    if scores.shape[0]!=len(answer):raise RuntimeError('candidate content position binding')
    return F.log_softmax(scores,dim=-1).gather(1,torch.tensor(answer)[:,None])[:,0]

def fit(model,prior,rows,neutral,arm,dim,eos):
    a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    a.load_state_dict(prior.state_dict(),strict=True);a.requires_grad_(True).train()
    start=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.0005,weight_decay=.001)
    rng=random.Random(SEED);order=list(range(len(rows)//2));rng.shuffle(order);losses=[]
    # Present both orders consecutively, exactly two complete passes
    # over 24 training rows. Both arms share order and starting weights.
    for step in range(STEPS):
        if step and step%len(rows)==0:rng.shuffle(order)
        ix=order[(step//2)%len(order)]*2+step%2
        r=rows[ix];ids,right,wrong=r['ids'],r['right'],r['wrong']
        opt.zero_grad(set_to_none=True)
        s=native(model,ids+right,adapter=a,arm='ce',grad=True)[len(ids)-1:]
        labels=torch.tensor(right+[eos]);ce=F.cross_entropy(s,labels)
        if s.shape[0]!=labels.numel():raise RuntimeError('CE position binding')
        preference=torch.zeros((),dtype=torch.float32)
        if arm!='ce':
            p=F.log_softmax(s[:-1],dim=-1).gather(1,torch.tensor(right)[:,None])[:,0]
            n=candidate_content(model,a,ids,wrong,grad=True)
            preference=content_preference(p,n,margin=MARGIN)
        loss=ce+PREFERENCE*preference
        if not torch.isfinite(loss):raise RuntimeError('loss nonfinite')
        loss.backward()
        kl=torch.zeros((),dtype=torch.float32)
        if arm=='retentive':
            row=neutral[step%len(neutral)]
            q=native(model,row['ids'],adapter=a,arm='ce',grad=True)[row['prompt_len']-1:]
            kl=retention_kl(row['ref'],q)
            if not torch.isfinite(kl):raise RuntimeError('retention nonfinite')
            (RETENTION*kl).backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if not all(p.grad is None or torch.isfinite(p.grad).all() for p in a.parameters()):raise RuntimeError('nonfinite gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(dict(step=step,ce=float(ce.detach()),
            preference=float(preference.detach()),neutral_kl=float(kl.detach())))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=start,after=model_hash(a),losses=losses,
        native_gradient_forwards=STEPS*(1+int(arm!='ce')+int(arm=='retentive')))

def options(model,tok,row,a,arm):
    ids=encode(tok,row['prompt']);scores={}
    for key in ('label','distractor'):
        tokens=content_ids(tok,row[key])
        logits=native(model,ids+tokens[:-1],adapter=a,arm=arm)[len(ids)-1:]
        lp=F.log_softmax(logits,dim=-1).gather(1,torch.tensor(tokens)[:,None])[:,0]
        scores[key]=dict(tokens=tokens,mean=float(lp.mean()),sum=float(lp.sum()))
    scores['mean_correct']=scores['label']['mean']>scores['distractor']['mean']
    scores['sum_correct']=scores['label']['sum']>scores['distractor']['sum']
    return scores

def evaluate(model,tok,prior,adapters):
    rows=[]
    for r in cohort(True):
        item={**r,'arms':{}}
        for arm in ('base','prior',*ARMS,'shuffle'):
            a=prior if arm=='prior' else adapters.get('retentive' if arm=='shuffle' else arm)
            v=generate(model,tok,r['prompt'],a,arm)
            v['correct']=None if r['label'] is None else normal(v['text'])==normal(r['label'])
            v['options']=None if r['label'] is None else options(model,tok,r,a,arm)
            item['arms'][arm]=v
        rows.append(item)
    return rows

def summarize(rows):
    skill=[r for r in rows if r['label'] is not None];neutral=[r for r in rows if r['label'] is None]
    return {arm:dict(correct=sum(r['arms'][arm]['correct'] is True for r in skill),
        both_orders=sum(all(r['arms'][arm]['correct'] is True for r in skill[i:i+2]) for i in range(0,len(skill),2)),
        option_mean_correct=sum(r['arms'][arm]['options']['mean_correct'] for r in skill),
        option_sum_correct=sum(r['arms'][arm]['options']['sum_correct'] for r in skill),
        neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral)) for arm in rows[0]['arms']}

def run(folder,prior_path):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev309-contrastive-retentive-acquisition-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_run=48126916637,prior_file=PRIOR_FILE,prior_state=PRIOR_STATE,materials={},training={},
        forced_only=True,local_activation_pass=False,general_semantic_gain_pass=False,autonomous_growth_pass=False,
        assimilation_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort(True)])
        prior=load_prior(prior_path,dim);(folder/'prior.safetensors').write_bytes(prior_path.read_bytes())
        rows=train_data(tok);neutral=neutral_data(model,tok);eos,_=eos_id(model)
        report['neutral_practice']=[{k:v for k,v in r.items() if k!='ref'} for r in neutral]
        adapters={}
        for arm in ARMS:
            a,record=fit(model,prior,rows,neutral,arm,dim,eos);adapters[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=record
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_state=PRIOR_STATE,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=evaluate(model,tok,prior,adapters);s=summarize(test);live=s['retentive']
        unchanged=model_hash(model)==start and model_hash(prior)==PRIOR_STATE and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        gain=live['correct']>=12 and live['correct']>=s['prior']['correct']+2 and live['correct']>=s['base']['correct']+4
        order=live['both_orders']>=5 and live['both_orders']>s['ce']['both_orders']
        preference=live['option_mean_correct']>=12 and live['option_mean_correct']>s['prior']['option_mean_correct']
        retention=live['neutral_exact']>=6 and live['neutral_exact']>s['contrastive']['neutral_exact'] and live['correct']>=s['contrastive']['correct']
        specific=live['correct']>s['shuffle']['correct']
        report.update(status='COMPLETED',rows=test,summary=s,source_and_prior_unchanged=unchanged,
            forced_gain_gate=gain,order_gate=order,option_preference_gate=preference,retention_gate=retention,
            source_shuffle_gate=specific,bounded_continuation_gate=unchanged and gain and order and preference and retention and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold core')
    prior=load_prior(folder/'prior.safetensors',r['hidden_size']);adapters={}
    for arm in ARMS:
        p=folder/(arm+'.safetensors');pin=r['materials'][arm]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=CausalInstructionAdapter(r['hidden_size'],width=WIDTH,max_fraction=CAP)
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        adapters[arm]=a
    rows=evaluate(model,tok,prior,adapters);exact=rows==r['rows'] and model_hash(model)==SOURCE and model_hash(prior)==PRIOR_STATE
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
