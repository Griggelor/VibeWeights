"""ABA A3: two additive, locally activated native language side experts.

Learn novel names for semantic rules over fresh concepts. Train through the
intact frozen LM head, not a bespoke classification head. Independent held
noun pairs, bilingual prompts, unrelated retention controls. First-token
behavior only, not unconstrained generation, general learning or autonomy.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,hidden,replacement
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent

# New invented rule names. TAVIK selects living things, NELUM manufactured objects.
# The definition is never included in the prompt. Label derives from paired data.
TRAIN=(('dog','chair'),('cat','hammer'),('oak','bicycle'),('fish','spoon'),
       ('rose','clock'),('horse','pencil'),('sparrow','bottle'),('grass','shoe'),
       ('Hund','Lampe'),('Eiche','Tasse'),('Frosch','Gabel'),('Tulpe','Schrank'),
       ('Maus','Schere'),('Biene','Koffer'),('Fichte','Hut'),('Kuh','Besen'))
HELD=(('otter','kettle'),('mushroom','envelope'),('willow','suitcase'),('penguin','candle'),
      ('fern','compass'),('whale','ladder'),('Igel','Schlüssel'),('Kaktus','Gürtel'),
      ('Fuchs','Trommel'),('Birke','Kochtopf'),('Libelle','Lineal'),('Schnecke','Regal'))
NEUTRAL_TRAIN=('What is the English word for rot?','Return the letter C.','Explain the meaning of a compass.',
               'What is 2 + 3?','Nenne die Farbe von Schnee.','Gib den Buchstaben D aus.',
               'Was ist ein Dreieck?','Übersetze das Wort house.')
NEUTRAL_HELD=('What color is coal?','Return only the letter X.','What is 8 minus 3?',
              'What is the opposite of cold?','Welche Farbe hat Gras?','Gib nur den Buchstaben Y aus.',
              'Was ist 6 plus 2?','Was ist das Gegenteil von laut?')
RULES=('TAVIK','NELUM')
SEED=298
STEPS=96
WIDTH=128
CAP=.25
COHORT=hashlib.sha256(json.dumps([TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cases(pairs,neutral,held):
    rows=[]
    for rule in RULES:
        for i,(living,artifact) in enumerate(pairs):
            swap=(i+(rule=='NELUM')+held)%2==1
            a,b=(artifact,living) if swap else (living,artifact)
            expected='B' if (rule=='TAVIK')==swap else 'A'
            de=i>=len(pairs)//2 if not held else i>=6
            # Held paraphrase, disjoint entities; no rule definitions.
            if de:
                text=(f'Nach {rule}: Welcher Eintrag ist auszuwählen? A: {a}. B: {b}. Antworte nur A oder B.'
                      if held else f'Wende Regel {rule} an. A: {a}; B: {b}. Gib nur A oder B aus.')
            else:
                text=(f'According to {rule}, which entry should be chosen? A: {a}. B: {b}. Reply A or B.'
                      if held else f'Apply rule {rule}. A: {a}; B: {b}. Return only A or B.')
            rows.append({'id':rule+'-'+str(i),'rule':rule,'prompt':text,'label':expected})
    rows.extend({'id':'neutral-'+str(i),'rule':None,'prompt':p,'label':None} for i,p in enumerate(neutral))
    return rows

def capture(model,tok,text,*,experts=(),mode='baseline'):
    state={};calls=[0,0]
    layers=model.model.layers;si=len(layers)//2-1;ti=len(layers)-1
    def read(_m,_args,out):
        calls[0]+=1;state['source']=hidden(out)[:,-1,:].detach().clone()
    def write(_m,_args,out):
        calls[1]+=1;h=hidden(out);state['target']=h[:,-1,:].detach().clone()
        if mode=='baseline':return None
        src=state['source']
        if mode=='self-only':src=state['target']
        if mode=='shuffle':src=src.roll(31,dims=-1)
        delta,receipt=collect_latent(experts,src,state['target'],max_fraction=CAP)
        state['receipt']=receipt
        y=h.clone();y[:,-1,:]+=delta
        return replacement(out,y)
    handles=[]
    try:
        handles.append(layers[si].register_forward_hook(read))
        handles.append(layers[ti].register_forward_hook(write))
        encoded=tok.apply_chat_template([{'role':'user','content':text}],tokenize=True,
            add_generation_prompt=True,return_dict=True,return_tensors='pt')
        if encoded['input_ids'].shape[0]!=1 or not 1<=encoded['input_ids'].shape[1]<=256 or not torch.all(encoded['attention_mask']==1):
            raise RuntimeError('prompt token ABI')
        with torch.no_grad():
            out=model(**encoded,use_cache=False)
        state['logits']=out.logits[0,-1].detach().clone()
    finally:
        for h in handles:h.remove()
    if calls!=[1,1] or not torch.isfinite(state['logits']).all():raise RuntimeError('native calls or logits')
    return state

def head(model,hidden):
    # Pinned GraniteMoe native norm, LM projection, logit scaling.
    return model.lm_head(model.model.norm(hidden))/model.config.logits_scaling

def check_head(model,row):
    with torch.no_grad():
        a=head(model,row['target'])[0]
    if not torch.allclose(a,row['logits'],atol=2e-4,rtol=2e-4):
        raise RuntimeError('cached native head not equivalent')
    return float((a-row['logits']).abs().max())

def fit(model,expert,rows,rule,mode,labels):
    pos=[r for r in rows if r['rule']==rule]
    neg=[r for r in rows if r['rule']!=rule]
    rng=random.Random(SEED);opt=torch.optim.AdamW(expert.parameters(),lr=.002,weight_decay=.001)
    initial=model_hash(expert);losses=[]
    for step in range(STEPS):
        p=rng.sample(pos,4);n=rng.sample(neg,4);batch=p+n
        target=torch.cat([r['target'] for r in batch])
        source=target if mode=='self-only' else torch.cat([r['source'] for r in batch])
        label=torch.tensor([labels[r['label']] for r in p])
        gate_target=torch.tensor([1.]*4+[0.]*4)
        opt.zero_grad(set_to_none=True)
        gate=F.binary_cross_entropy_with_logits(expert.relevance_logits(source,target),gate_target)
        delta=expert.residual(source[:4],target[:4])
        loss=F.cross_entropy(head(model,target[:4]+delta),label)+gate
        if not torch.isfinite(loss):raise RuntimeError('nonfinite training')
        loss.backward();torch.nn.utils.clip_grad_norm_(expert.parameters(),1.);opt.step()
        if step%12==0 or step==STEPS-1:losses.append(float(loss.detach()))
    expert.eval().requires_grad_(False)
    return {'steps':STEPS,'before':initial,'after':model_hash(expert),'loss_samples':losses}

def target_ids(tok):
    ids={}
    for label in ('A','B'):
        encoded=tok.encode(label,add_special_tokens=False)
        if len(encoded)!=1 or tok.decode(encoded).strip()!=label:raise RuntimeError('target token ABI')
        ids[label]=encoded[0]
    if len(set(ids.values()))!=2:raise RuntimeError('target ids')
    return ids

def evaluate(model,tok,rows,experts,labels,*,stage):
    arms=('baseline','learned','self-only','shuffle','remove-first','remove-second') if stage=='both' else ('baseline','learned','self-only')
    result=[]
    for r in rows:
        item={**r,'arms':{}}
        ref=capture(model,tok,r['prompt'])
        for arm in arms:
            if arm=='baseline':v=ref
            else:
                chosen=experts['self-only'] if arm=='self-only' else experts['learned']
                if arm=='remove-first':chosen=chosen[1:]
                if arm=='remove-second':chosen=chosen[:1]
                v=capture(model,tok,r['prompt'],experts=chosen,mode=arm)
            scores=v['logits'];token=int(scores.argmax());decoded=tok.decode([token]).strip()
            choice=max(labels,key=lambda k:float(scores[labels[k]]))
            lp=F.log_softmax(ref['logits'].double(),-1);q=F.log_softmax(scores.double(),-1)
            item['arms'][arm]={'top_token':token,'decoded':decoded,'choice':choice,
                'correct':None if r['label'] is None else decoded==r['label'],
                'choice_correct':None if r['label'] is None else choice==r['label'],
                'kl':float((lp.exp()*(lp-q)).sum()),'sha256':tensor_hash(scores),
                'receipt':v.get('receipt')}
        result.append(item)
    return result

def summarize(rows,stage):
    arms=rows[0]['arms'];summary={}
    for arm in arms:
        summary[arm]={}
        for rule in (*RULES,None):
            subset=[r for r in rows if r['rule']==rule]
            summary[arm][rule or 'neutral']={
                'n':len(subset),'correct':sum(r['arms'][arm]['correct'] is True for r in subset),
                'choice_correct':sum(r['arms'][arm]['choice_correct'] is True for r in subset),
                'same_top_token':sum(r['arms'][arm]['top_token']==r['arms']['baseline']['top_token'] for r in subset),
                'mean_kl':sum(r['arms'][arm]['kl'] for r in subset)/len(subset),
                'active':sum(bool((r['arms'][arm]['receipt'] or {}).get('active')) for r in subset),
                'correct_local_activation':sum((r['arms'][arm]['receipt'] or {}).get('active')==([rule] if rule else []) for r in subset)}
    return summary

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report={'contract':'dev298-native-semantic-side-experts-v1','cohort':COHORT,'revision':REV,
        'model':MODEL,'training_steps_per_expert':STEPS,'source_updates':0,
        'general_language_gain_pass':False,'autonomous_growth_pass':False,'assimilation_pass':False,'promotion':False}
    try:
        model,tok,path=load_source();start=model_hash(model);dim=model.config.hidden_size
        labels=target_ids(tok);report.update(source_state_before=start,labels=labels,hidden_size=dim,
            source_files={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob('*')) if f.is_file()})
        train=cases(TRAIN,NEUTRAL_TRAIN,False);held=cases(HELD,NEUTRAL_HELD,True)
        cache=[{**r,**capture(model,tok,r['prompt'])} for r in train]
        report['head_parity_max_error']=max(check_head(model,r) for r in cache)
        report['training_activations']=[{'id':r['id'],'source':tensor_hash(r['source']),'target':tensor_hash(r['target'])} for r in cache]
        experts={'learned':[],'self-only':[]};report['training']={};report['files']={}
        for i,rule in enumerate(RULES):
            for mode in experts:
                torch.manual_seed(SEED+i)
                e=AdaptiveLatentExpert(rule,dim,width=WIDTH,max_fraction=CAP)
                key=mode+'-'+rule
                report['training'][key]=fit(model,e,cache,rule,mode,labels)
                experts[mode].append(e)
                p=folder/(key+'.safetensors');save_file(e.state_dict(),p)
                report['files'][key]={'file':sha_file(p),'state':model_hash(e)}
            # Stage one retention baseline, no use of held results in training.
            if i==0:
                first=evaluate(model,tok,held,experts,labels,stage='first')
                report['first_rows']=first;report['first_summary']=summarize(first,'first')
        rows=evaluate(model,tok,held,experts,labels,stage='both');s=summarize(rows,'both')
        old=report['first_summary']['learned']['TAVIK']['correct']
        live=s['learned'];base=s['baseline'];matched=s['self-only']
        unchanged=model_hash(model)==start and all(model_hash(e)==report['files'][mode+'-'+e.id]['state'] for mode,es in experts.items() for e in es)
        # Native unrestricted first-token success is the principal bounded gain.
        # Choice-only scores remain secondary diagnostics, never substitutes.
        gain=all(live[k]['correct']>=9 and live[k]['correct']>=base[k]['correct']+3 for k in RULES)
        retention=live['TAVIK']['correct']>=old and live['neutral']['same_top_token']==len(NEUTRAL_HELD)
        activation=all(live[k]['correct_local_activation']>=10 for k in RULES) and live['neutral']['active']==0
        causal=all(live[k]['correct']>s['remove-first' if k=='TAVIK' else 'remove-second'][k]['correct'] for k in RULES)
        specific=all(live[k]['correct']>s['shuffle'][k]['correct'] and live[k]['correct']>matched[k]['correct'] for k in RULES)
        report.update(status='COMPLETED',rows=rows,summary=s,source_unchanged=unchanged,
            bounded_gain_gate=unchanged and gain,retention_gate=retention,local_activation_gate=activation,
            causal_removal_gate=causal,source_specific_gate=specific,
            a3_bounded_gate=unchanged and gain and retention and activation and causal and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    report=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if report['status']!='COMPLETED' or report['cohort']!=COHORT:raise RuntimeError('cold report binding')
    model,tok,_=load_source_offline()
    if model_hash(model)!=report['source_state_before']:raise RuntimeError('cold source hash')
    experts={'learned':[],'self-only':[]}
    for mode in experts:
        for rule in RULES:
            key=mode+'-'+rule;p=folder/(key+'.safetensors');pin=report['files'][key]
            if sha_file(p)!=pin['file']:raise RuntimeError('adapter file integrity')
            e=AdaptiveLatentExpert(rule,report['hidden_size'],width=WIDTH,max_fraction=CAP)
            e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
            if model_hash(e)!=pin['state']:raise RuntimeError('adapter state integrity')
            experts[mode].append(e)
    rows=evaluate(model,tok,cases(HELD,NEUTRAL_HELD,True),experts,target_ids(tok),stage='both')
    exact=rows==report['rows'] and model_hash(model)==report['source_state_before']
    dump(folder/'cold.json',{'cold_exact':exact,'training_steps':0,'rows':rows})
    if not exact:raise RuntimeError('cold native parity')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='train' else cold)(a.output)

if __name__=='__main__':main()
