"""ABA A3f: learn qualified functional relations without demonstration context.

Teacher qualification occurs on independent validation before training.
Free generation and whole-option likelihood are distinct diagnostics.
No gate/router, no admission, no text demonstration in student inference.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_causal_instruction import (native,MODEL,REV,SOURCE,WIDTH,CAP,
    CausalInstructionAdapter,MAX_PREFIX,load_source,load_source_offline,eos_id,model_hash,tensor_hash,sha_file,dump)
from probe_granite_language_curriculum import DEMO,SYS,normalized

# (purpose, correct object, incompatible alternative). All new objects and
# purposes, separate from dev307 evaluation. Both option orders per pair.
TRAIN={
 'en':(('remove a cork','corkscrew','comb'),('magnify small cells','microscope','doormat'),
       ('strain cooked pasta','colander','notepad'),('light a camping stove','lighter','purse'),
       ('hold hot cookware','oven mitt','bookmark'),('find north','compass','cushion'),
       ('fasten two sheets of paper','stapler','sandal'),('water a seedling','watering can','wallet')),
 'de':(('einen Nagel aus Holz ziehen','Zange','Teppich'),('Teig ausrollen','Nudelholz','Rucksack'),
       ('eine Suppe umrühren','Kochlöffel','Vorhang'),('einen Reifen aufpumpen','Luftpumpe','Kerze'),
       ('Farbe auf eine Wand auftragen','Farbrolle','Bilderrahmen'),('Obst schälen','Sparschäler','Handtasche'),
       ('Flüssigkeit durch eine enge Öffnung gießen','Trichter','Krawatte'),('eine Schraube mit Innensechskant drehen','Inbusschlüssel','Kissenbezug'))
}
VAL={
 'en':(('dig a planting hole','spade','napkin'),('filter coffee grounds','coffee filter','picture frame')),
 'de':(('Eis von einer Autoscheibe entfernen','Eiskratzer','Gürtel'),('die Lautstärke eines Radios regeln','Drehknopf','Schneebesen'))
}
HELD={
 'en':(('grate cheese','grater','envelope'),('move a heavy crate on wheels','dolly','hairbrush'),
       ('measure an electric voltage','voltmeter','pencil case'),('sift flour','sieve','necklace')),
 'de':(('einen Stromkreis manuell öffnen','Schalter','Serviette'),
       ('das Gewicht eines Pakets bestimmen','Waage','Sonnenbrille'),('ein Seil durchtrennen','Messer','Tischdecke'),
       ('die Tiefe eines Gewässers messen','Echolot','Kleiderbügel'))
}
NEUTRAL=(('en','Return only the word orange.'),('en','What is 6 minus 2?'),
         ('de','Gib nur das Wort grün aus.'),('de','Was ist 8 minus 5?'))
FORMAT_DEMO={
 'en':(('Return only the word cloud.','cloud'),('Return only the word river.','river')),
 'de':(('Gib nur das Wort Wolke aus.','Wolke'),('Gib nur das Wort Fluss aus.','Fluss'))}
ARMS=('ce','distill','self-distill')
SEED=308;STEPS=96;BUDGET=16;ALPHA=.5
COHORT=hashlib.sha256(json.dumps([TRAIN,VAL,HELD,NEUTRAL,FORMAT_DEMO,DEMO,SYS],
    ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(split):
    rows=[]
    for lang,pairs in {'train':TRAIN,'val':VAL,'held':HELD}[split].items():
        for i,(purpose,right,wrong) in enumerate(pairs):
            for rev in (False,True):
                a,b=(wrong,right) if rev else (right,wrong)
                if lang=='en':
                    prompt=(f'Which object is normally used to {purpose}: {a} or {b}? Give only its name.' if split=='held'
                        else f'Which object is used to {purpose}: {a} or {b}? Return only the object name.')
                else:
                    prompt=(f'Welches Hilfsmittel dient gewöhnlich dazu, {purpose}: {a} oder {b}? Nur den Namen nennen.' if split=='held'
                        else f'Welcher Gegenstand eignet sich für folgende Aufgabe: {purpose}, {a} oder {b}? Nur den Namen ausgeben.')
                rows.append(dict(id=f'{lang}-{i}-{rev}',language=lang,prompt=prompt,label=right,distractor=wrong,reverse=rev))
    if split=='held':
        rows.extend(dict(id=f'neutral-{i}',language=l,prompt=p,label=None,distractor=None,reverse=None)
            for i,(l,p) in enumerate(NEUTRAL))
    return rows

def encode(tok,row,framing):
    lang=row['language'];msgs=[dict(role='system',content=SYS[lang])]
    if framing=='teacher':
        demos=[(p,a) for f,l,p,a in DEMO if f=='relation' and l==lang]
    elif framing=='format-demo':demos=FORMAT_DEMO[lang]
    else:demos=[]
    for p,a in demos:msgs.extend([dict(role='user',content=p),dict(role='assistant',content=a)])
    msgs.append(dict(role='user',content=row['prompt']))
    x=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=MAX_PREFIX-BUDGET:
        raise RuntimeError('prompt budget')
    return ids

def whole_answer(text,label,lang):
    # Frozen finite article/answer-envelope grammar, not a semantic oracle.
    if label is None:return None,None
    t=normalized(text);a=normalized(label)
    articles=('a ','an ','the ') if lang=='en' else ('der ','die ','das ','ein ','eine ','einen ')
    prefixes=('answer: ','the answer is ') if lang=='en' else ('antwort: ','die antwort ist ')
    allowed={a}|{x+a for x in articles}
    allowed|={p+x for p in prefixes for x in tuple(allowed)}
    return t==a,t in allowed

def generate(model,tok,row,arm,adapter=None):
    framing=arm if arm in ('teacher','format-demo') else 'plain'
    ids=encode(tok,row,framing);tail=[];hashes=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        scores=native(model,ids+tail,adapter=adapter,arm=arm)[-1]
        token=int(scores.argmax());tail.append(token);hashes.append(tensor_hash(scores))
        if token in ends:break
    response=tok.decode(tail,skip_special_tokens=True)
    exact,bounded=whole_answer(response,row['label'],row['language'])
    return dict(tokens=tail,text=response,exact=exact,bounded=bounded,logit_hashes=hashes)

def option_scores(model,tok,row,arm,adapter):
    ids=encode(tok,row,arm if arm in ('teacher','format-demo') else 'plain')
    result={}
    for name in ('label','distractor'):
        answer=tok.encode(row[name],add_special_tokens=False)
        if not 1<=len(answer)<BUDGET:raise RuntimeError('option token budget')
        # Score only candidate content tokens, not EOS or formatting; mean and
        # sum reported separately because length normalization can bias ranking.
        scores=native(model,ids+answer[:-1],adapter=adapter,arm=arm)[len(ids)-1:]
        if scores.shape[0]!=len(answer):raise RuntimeError('option position binding')
        lp=F.log_softmax(scores,dim=-1).gather(1,torch.tensor(answer)[:,None])[:,0]
        result[name]=dict(tokens=answer,mean_logprob=float(lp.mean()),sum_logprob=float(lp.sum()))
    result['correct_mean']=result['label']['mean_logprob']>result['distractor']['mean_logprob']
    result['correct_sum']=result['label']['sum_logprob']>result['distractor']['sum_logprob']
    return result

def validation(model,tok):
    rows=[]
    for r in cohort('val'):
        rows.append({**r,'arms':{a:generate(model,tok,r,a) for a in ('base','teacher','format-demo')}})
    return rows

def counts(rows,arm):
    skill=[r for r in rows if r['label'] is not None]
    return dict(correct=sum(r['arms'][arm]['bounded'] is True for r in skill),
        exact=sum(r['arms'][arm]['exact'] is True for r in skill),
        languages={l:sum(r['arms'][arm]['bounded'] is True for r in skill if r['language']==l) for l in ('en','de')},
        both_orders=sum(all(r['arms'][arm]['bounded'] is True for r in skill[i:i+2]) for i in range(0,len(skill),2)))

def teacher_gate(rows):
    x=counts(rows,'teacher')
    return x['correct']>=6 and all(v>=3 for v in x['languages'].values())

def train_data(model,tok):
    rows=[];eos,_=eos_id(model)
    for r in cohort('train'):
        ids=encode(tok,r,'plain');teacher_ids=encode(tok,r,'teacher')
        answer=tok.encode(r['label'],add_special_tokens=False)
        if not 1<=len(answer)<BUDGET or normalized(tok.decode(answer))!=normalized(r['label']):
            raise RuntimeError('answer tokens')
        with torch.no_grad():t=native(model,teacher_ids+answer)[len(teacher_ids)-1:].detach().clone()
        labels=torch.tensor(answer+[eos],dtype=torch.long)
        if t.shape[0]!=labels.numel():raise RuntimeError('teacher position binding')
        rows.append(dict(id=r['id'],ids=ids+answer,prompt_len=len(ids),labels=labels,teacher=t,teacher_sha256=tensor_hash(t)))
    return rows

def fit(model,rows,arm,dim):
    torch.manual_seed(SEED);a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    initial=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    rng=random.Random(SEED);order=list(range(len(rows)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        r=rows[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        s=native(model,r['ids'],adapter=a,arm=arm,grad=True)[r['prompt_len']-1:]
        if s.shape!=r['teacher'].shape:raise RuntimeError('student position binding')
        ce=F.cross_entropy(s,r['labels'])
        logp=F.log_softmax(r['teacher'],dim=-1)
        kd=(logp.exp()*(logp-F.log_softmax(s,dim=-1))).sum(-1).mean()
        loss=ce if arm=='ce' else ce+ALPHA*kd
        if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('frozen gradient leak')
        if not any(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().max()>0 for p in a.parameters()):
            raise RuntimeError('candidate gradient missing')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%12==0 or step==STEPS-1:losses.append(dict(step=step,ce=float(ce.detach()),kl=float(kd.detach()),loss=float(loss.detach())))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        parameters=sum(p.numel() for p in a.parameters()))

def evaluate(model,tok,adapters):
    rows=[]
    for r in cohort('held'):
        row={**r,'arms':{}}
        for arm in ('base','teacher','format-demo',*ARMS,'shuffle'):
            a=adapters.get('distill' if arm=='shuffle' else arm)
            v=generate(model,tok,r,arm,a)
            v['option_scores']=None if r['label'] is None else option_scores(model,tok,r,arm,a)
            row['arms'][arm]=v
        rows.append(row)
    return rows

def summarize(rows):
    result={}
    for arm in rows[0]['arms']:
        s=counts(rows,arm);skill=[r for r in rows if r['label'] is not None];neutral=[r for r in rows if r['label'] is None]
        s.update(option_mean_correct=sum(r['arms'][arm]['option_scores']['correct_mean'] for r in skill),
            option_sum_correct=sum(r['arms'][arm]['option_scores']['correct_sum'] for r in skill),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral))
        result[arm]=s
    return result

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev308-functional-relation-distillation-v1',cohort=COHORT,model=MODEL,revision=REV,
        materials={},training={},steps_per_arm=STEPS,trained=False,forced_only=True,local_activation_pass=False,
        general_semantic_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False,admission=False,
        bounded_forced_competence_gate=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim)
        report['held_input_lengths']=[dict(id=r['id'],plain=len(encode(tok,r,'plain')),teacher=len(encode(tok,r,'teacher')),
            format_demo=len(encode(tok,r,'format-demo'))) for r in cohort('held')]
        val=validation(model,tok);qualified=teacher_gate(val)
        report.update(validation=val,validation_summary={a:counts(val,a) for a in ('base','teacher','format-demo')},
            teacher_validation_gate=qualified)
        dump(folder/'validation.json',dict(cohort=COHORT,validation=val,qualified=qualified))
        report['validation_sha256']=sha_file(folder/'validation.json')
        if not qualified:
            report.update(status='COMPLETED',source_unchanged=model_hash(model)==start,held_executed=False,optimizer_steps=0)
            return
        rows=train_data(model,tok)
        report['teacher_calls']=len(rows);report['teacher_state_pins']=[dict(id=r['id'],sha256=r['teacher_sha256'],
            positions=r['labels'].numel()) for r in rows]
        adapters={}
        for arm in ARMS:
            a,record=fit(model,rows,arm,dim);adapters[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=record
        dump(folder/'preheld.json',dict(cohort=COHORT,validation_sha256=report['validation_sha256'],
            materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=evaluate(model,tok,adapters);s=summarize(test);live=s['distill']
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        teacher=s['teacher']['correct']>=12 and all(v>=5 for v in s['teacher']['languages'].values())
        gain=live['correct']>=12 and live['correct']>=s['base']['correct']+4 and live['both_orders']>=5
        # Semantic option preference must also improve on the intact base;
        # output-format improvement alone does not qualify.
        preference=live['option_mean_correct']>=12 and live['option_mean_correct']>=s['base']['option_mean_correct']+2
        distill=live['correct']>s['ce']['correct']
        specific=live['correct']>max(s['self-distill']['correct'],s['shuffle']['correct'])
        report.update(status='COMPLETED',trained=True,held_executed=True,optimizer_steps=STEPS*len(ARMS),
            rows=test,summary=s,source_unchanged=unchanged,teacher_held_gate=teacher,forced_gain_gate=gain,
            option_preference_gate=preference,distillation_gate=distill,source_specific_gate=specific,
            bounded_forced_competence_gate=unchanged and teacher and gain and preference and distill and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'validation.json')!=r['validation_sha256']:
        raise RuntimeError('cold validation pin')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    val=validation(model,tok);exact=val==r['validation'] and teacher_gate(val)==r['teacher_validation_gate']
    out=dict(validation=val,training_steps=0,held_executed=r['held_executed'])
    if r['trained']:
        if sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold preheld pin')
        adapters={}
        for arm in ARMS:
            p=folder/(arm+'.safetensors');pin=r['materials'][arm]
            if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
            a=CausalInstructionAdapter(r['hidden_size'],width=WIDTH,max_fraction=CAP)
            a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
            if model_hash(a)!=pin['state']:raise RuntimeError('cold adapter')
            adapters[arm]=a
        rows=evaluate(model,tok,adapters);exact=exact and rows==r['rows'];out['rows']=rows
    exact=exact and model_hash(model)==SOURCE
    dump(folder/'cold.json',dict(cold_exact=exact,**out))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output)
if __name__=='__main__':main()
