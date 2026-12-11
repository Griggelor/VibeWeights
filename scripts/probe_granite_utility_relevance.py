"""ABA A3d: local utility-based activation on frozen dev299 experts.

Training labels from real full-vocabulary frozen native-head interventions
on authorized examples, no held labels passed to gates at inference.
First-position diagnostics only; not a new competence or full generation.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import load_file,save_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline
from probe_granite_span_attention import capture,encode,batch,head,RULES,WIDTH,CAP
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.span_latent import SpanLatentExpert,LocalUtilityGate,UtilitySpanExpert

PINS={
 'MIRAL':{'file':'866419214f4b7ad339d28778da01022dcd0cbc0e19b9325828df90d74c60559d','state':'8a362484a115cbd29a2c350c0a54526c9e8e59c78f42790a4499ec113dd47670'},
 'KOVEN':{'file':'3a7588e3dd69bc600f636b6f040c5aa263ec7acc89ef86182213d9f96ffa65c1','state':'e96edc4444a1b4d9ee53ffae9ba153219b3426f8cef1466125b29860b055e5d1'}}
SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
TRAIN=(('pickle','mitten'),('radish','apron'),('yogurt','parka'),('cherry','tie'),
       ('olive','hoodie'),('raisin','robe'),('Brombeere','Jackett'),('Kürbis','Krawatte'),
       ('Zitrone','Nachthemd'),('Sellerie','Anzug'),('Erbse','Umhang'),('Kirsche','Parka'))
VAL=(('fig','poncho'),('celery','overcoat'),('Quitte','Bademantel'),('Roggen','Kapuzenjacke'))
HELD=(('asparagus','beret'),('nectarine','tunic'),('hazelnut','shawl'),('beetroot','waistcoat'),
      ('Johannisbeere','Regenjacke'),('Mandel','Schürze'),('Rettich','Fäustling'),('Pfifferling','Strumpf'))
NEG_TRAIN=('What is a bicycle?','Return only the word MIRAL.','Spell KOVEN backwards.','Is MIRAL a word?',
           'Repeat KOVEN, do not apply a rule.','Translate moon into German.','What is 4+5?',
           'Gib nur MIRAL aus.','Was ist eine Blume?','Buchstabiere KOVEN.','Nenne einen Fluss.',
           'Übersetze das Wort MIRAL nicht. Wiederhole es.','Was ist 8 minus 3?','Schreibe nur KOVEN.')
NEG_VAL=('Repeat the name MIRAL.','Is KOVEN a number?','Nenne eine Farbe.','Schreibe MIRAL.')
NEG_HELD=('Copy KOVEN exactly.','Count the letters in MIRAL.','What is 10 minus 4?','Name a fruit.',
          'Schreibe nur das Wort KOVEN.','Ist MIRAL ein Ortsname?','Was ist das Gegenteil von hell?',
          'Nenne ein Kleidungsstück.')
SEED=305;STEPS=120;GATE_WIDTH=48
THRESHOLDS=(-1.,0.,1.,2.,3.,5.,8.)
COHORT=hashlib.sha256(json.dumps([TRAIN,VAL,HELD,NEG_TRAIN,NEG_VAL,NEG_HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    pairs,negative={'train':(TRAIN,NEG_TRAIN),'val':(VAL,NEG_VAL),'held':(HELD,NEG_HELD)}[split]
    rows=[]
    for rule in RULES:
        for i,(food,wear) in enumerate(pairs):
            de=i>=len(pairs)//2
            for rev in (False,True):
                a,b=(wear,food) if rev else (food,wear)
                if split=='held':
                    text=(f'Nach {rule}: {a} oder {b}? Nur die Auswahl.' if de
                        else f'Using {rule}, choose {a} or {b}. Only the choice.')
                else:
                    text=(f'Wende {rule} an: {a}, {b}. Nur das Wort.' if de
                        else f'Apply {rule} to {a}, {b}. Just the word.')
                rows.append(dict(id=f'{rule}-{i}-{rev}',rule=rule,prompt=text,label=food if rule=='MIRAL' else wear))
    rows.extend(dict(id=f'neutral-{i}',rule=None,prompt=t,label=None) for i,t in enumerate(negative))
    return rows

def load_experts(folder,dim):
    out=[]
    for rule in RULES:
        p=folder/('learned-'+rule+'.safetensors');pin=PINS[rule]
        if sha_file(p)!=pin['file']:raise RuntimeError('dev299 file pin')
        e=SpanLatentExpert(rule,dim,width=WIDTH,max_fraction=CAP)
        e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
        if model_hash(e)!=pin['state']:raise RuntimeError('dev299 state pin')
        out.append(e)
    return out

@torch.no_grad()
def cache(model,tok,experts,split):
    result=[]
    for r in cohort(split):
        ids=encode(tok,r['prompt']);v=capture(model,ids)
        p=v['mid'];t=v['final'][:,-1,:];base=v['logits']
        if not torch.allclose(head(model,t)[0],base,atol=2e-4,rtol=2e-4):
            raise RuntimeError('native head parity')
        # First target token only, not the entire word or free generation.
        label=None if r['label'] is None else tok.encode(r['label'],add_special_tokens=False)[0]
        gains={};forced={};labels={}
        for e in experts:
            g,d,_=e.evaluate(p,t);scores=head(model,t+d)[0]
            if not torch.isfinite(scores).all():raise RuntimeError('forced logits')
            gain=None if label is None else float(scores.log_softmax(-1)[label]-base.log_softmax(-1)[label])
            gains[e.id]=gain
            forced[e.id]=dict(native_gate=float(g[0]),logit_sha256=tensor_hash(scores),
                top1=int(scores.argmax()),first_token_gain=gain)
            # Only activate when authorized rule applies AND causal contribution
            # improved first target token log-probability by >= .1 nat.
            labels[e.id]=int(r['rule']==e.id and gain is not None and gain>=.1)
        result.append({**r,'ids':ids,'mid':p,'final':v['final'],'target_token':label,
            'base_top1':int(base.argmax()),'base_logit_sha256':tensor_hash(base),
            'forced':forced,'utility_labels':labels})
    return result

def fit(rows,rule,mode,dim):
    torch.manual_seed(SEED);gate=LocalUtilityGate(dim,GATE_WIDTH)
    start=model_hash(gate);opt=torch.optim.AdamW(gate.parameters(),lr=.002,weight_decay=.001)
    def label(r):return r['utility_labels'][rule] if mode=='utility' else int(r['rule']==rule)
    pos=[r for r in rows if label(r)];neg=[r for r in rows if not label(r)]
    rng=random.Random(SEED);losses=[]
    # No positive evidence -> fit negatives only, do not fabricate positive labels.
    for step in range(STEPS):
        selected=rng.choices(pos,k=6)+rng.choices(neg,k=6) if pos and neg else rng.choices(rows,k=12)
        p,t,m=batch(selected,'learned')
        opt.zero_grad(set_to_none=True)
        loss=F.binary_cross_entropy_with_logits(gate(p,t,m),torch.tensor([float(label(r)) for r in selected]))
        if not torch.isfinite(loss):raise RuntimeError('gate training')
        loss.backward();torch.nn.utils.clip_grad_norm_(gate.parameters(),1.);opt.step()
        if step%20==0 or step==STEPS-1:losses.append(float(loss.detach()))
    gate.eval().requires_grad_(False)
    return gate,dict(steps=STEPS,before=start,after=model_hash(gate),positive=len(pos),negative=len(neg),losses=losses)

@torch.no_grad()
def calibrate(gate,rows,rule,mode):
    scores=[float(gate(r['mid'],r['final'][:,-1,:])[0]) for r in rows]
    labels=[r['utility_labels'][rule] if mode=='utility' else int(r['rule']==rule) for r in rows]
    # False positives cost twice as much as false negatives, fixed before held.
    trials=[]
    for t in THRESHOLDS:
        fp=sum(s>=t and not y for s,y in zip(scores,labels))
        fn=sum(s<t and y for s,y in zip(scores,labels))
        trials.append(dict(threshold=t,fp=fp,fn=fn,cost=2*fp+fn))
    best=min(trials,key=lambda t:(t['cost'],t['fp'],-t['threshold']))
    return best['threshold'],dict(trials=trials,scores=scores,labels=labels,selected=best)

def evaluate(model,tok,experts,gates):
    rows=[]
    for r in cohort('held'):
        ids=encode(tok,r['prompt']);v=capture(model,ids)
        label=None if r['label'] is None else tok.encode(r['label'],add_special_tokens=False)[0]
        item={**r,'target_token':label,'arms':{}}
        ref=v['logits'];lp=ref.log_softmax(-1)
        for arm in ('base','original','task','utility'):
            if arm=='base':state=v
            else:
                es=experts if arm=='original' else gates[arm]
                state=capture(model,ids,experts=es,mode='learned')
            logits=state['logits'];top=int(logits.argmax())
            item['arms'][arm]=dict(top1=top,first_token_correct=None if label is None else top==label,
                target_logprob_delta=None if label is None else float(logits.log_softmax(-1)[label]-lp[label]),
                exact_base=torch.equal(logits,ref),receipt=state.get('receipt'),
                logit_sha256=tensor_hash(logits))
        rows.append(item)
    return rows

def summary(rows):
    out={}
    for arm in rows[0]['arms']:
        skill=[r for r in rows if r['rule'] is not None];neutral=[r for r in rows if r['rule'] is None]
        def active(r):return (r['arms'][arm]['receipt'] or {}).get('active',[])
        out[arm]=dict(first_token_correct=sum(r['arms'][arm]['first_token_correct'] is True for r in skill),
            positive_gain=sum(r['arms'][arm]['target_logprob_delta']>=.1 for r in skill),
            negative_gain=sum(r['arms'][arm]['target_logprob_delta']<=-.1 for r in skill),
            mean_target_logprob_delta=sum(r['arms'][arm]['target_logprob_delta'] for r in skill)/len(skill),
            neutral_exact=sum(r['arms'][arm]['exact_base'] for r in neutral),
            neutral_active=sum(bool(active(r)) for r in neutral),
            wrong_rule_active=sum(any(e!=r['rule'] for e in active(r)) for r in skill),
            correct_rule_active=sum(r['rule'] in active(r) for r in skill))
    return out

def train(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev305-local-utility-relevance-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_run=48110160932,prior_experts=PINS,materials={},training={},calibration={},
        semantic_gain_pass=False,autonomous_growth_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source state pin')
        report.update(source_state_before=start,hidden_size=dim)
        experts=load_experts(prior,dim)
        for rule in RULES:
            p=prior/('learned-'+rule+'.safetensors');(folder/p.name).write_bytes(p.read_bytes())
        practice=cache(model,tok,experts,'train');validation=cache(model,tok,experts,'val')
        report['practice']=[{k:v for k,v in r.items() if k not in ('mid','final')} for r in practice]
        report['validation']=[{k:v for k,v in r.items() if k not in ('mid','final')} for r in validation]
        gates={'task':[],'utility':[]}
        for e in experts:
            for mode in gates:
                key=mode+'-'+e.id;g,fit_report=fit(practice,e.id,mode,dim)
                threshold,cal=calibrate(g,validation,e.id,mode)
                p=folder/(key+'.safetensors');save_file(g.state_dict(),p)
                report['materials'][key]=dict(file=sha_file(p),state=model_hash(g),threshold=threshold)
                report['training'][key]=fit_report;report['calibration'][key]=cal
                gates[mode].append(UtilitySpanExpert(e,g,threshold=threshold))
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],training=report['training'],calibration=report['calibration']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        rows=evaluate(model,tok,experts,gates);s=summary(rows);u=s['utility']
        unchanged=model_hash(model)==start and all(model_hash(e)==PINS[e.id]['state'] for e in experts)
        retention=u['neutral_exact']==len(NEG_HELD) and u['neutral_active']==0
        usefulness=u['positive_gain']>0 and u['mean_target_logprob_delta']>0 and u['first_token_correct']>=s['base']['first_token_correct']
        selectivity=u['negative_gain']<s['original']['negative_gain'] and u['mean_target_logprob_delta']>s['task']['mean_target_logprob_delta']
        report.update(status='COMPLETED',rows=rows,summary=s,source_and_experts_unchanged=unchanged,
            neutral_retention_gate=retention,nontrivial_utility_gate=usefulness,utility_selectivity_gate=selectivity,
            bounded_gate=unchanged and retention and usefulness and selectivity)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold core')
    experts=load_experts(folder,r['hidden_size']);gates={'task':[],'utility':[]}
    for e in experts:
        for mode in gates:
            key=mode+'-'+e.id;p=folder/(key+'.safetensors');pin=r['materials'][key]
            if sha_file(p)!=pin['file']:raise RuntimeError('cold gate file')
            g=LocalUtilityGate(r['hidden_size'],GATE_WIDTH);g.load_state_dict(load_file(p),strict=True);g.eval().requires_grad_(False)
            if model_hash(g)!=pin['state']:raise RuntimeError('cold gate state')
            gates[mode].append(UtilitySpanExpert(e,g,threshold=pin['threshold']))
    rows=evaluate(model,tok,experts,gates)
    exact=rows==r['rows'] and model_hash(model)==SOURCE and all(model_hash(e)==PINS[e.id]['state'] for e in experts)
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='train':
        if a.prior is None:raise RuntimeError('prior experts required')
        train(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
