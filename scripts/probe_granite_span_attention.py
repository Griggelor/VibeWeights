"""ABA A3b: native prefix attention, generated noun answers, new cohort.

Teacher-forced training only; evaluation free greedy generation, no constrained
vocabulary and no held labels in the model or the side expert. Compare full
midpoint prefix against final-layer prefix and shuffled feature control.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,hidden,replacement
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_granite_adaptive_latent import head
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.span_latent import SpanLatentExpert,collect_span,MAX_TOKENS

RULES=('MIRAL','KOVEN')
TRAIN_EN=(('apple','coat'),('bread','hat'),('carrot','shoe'),('banana','glove'),('cheese','shirt'),
          ('rice','sock'),('peach','scarf'),('potato','jacket'),('pear','belt'),('grape','dress'),
          ('tomato','skirt'),('corn','boot'),('plum','sweater'),('melon','trousers'),('onion','vest'),('bean','cap'))
TRAIN_DE=(('Apfel','Mantel'),('Brot','Hut'),('Karotte','Schuh'),('Banane','Handschuh'),('Käse','Hemd'),
          ('Reis','Socke'),('Pfirsich','Schal'),('Kartoffel','Jacke'),('Birne','Gürtel'),('Traube','Kleid'),
          ('Tomate','Rock'),('Mais','Stiefel'),('Pflaume','Pullover'),('Melone','Hose'),('Zwiebel','Weste'),('Bohne','Mütze'))
HELD_EN=(('cucumber','raincoat'),('strawberry','necklace'),('oatmeal','helmet'),('pineapple','sandals'),
         ('lentils','cardigan'),('broccoli','blouse'))
HELD_DE=(('Gurke','Regenmantel'),('Erdbeere','Halskette'),('Haferbrei','Helm'),('Ananas','Sandalen'),
         ('Linsen','Strickjacke'),('Brokkoli','Bluse'))
NEUTRAL_TRAIN=('What is a river?','Return the word blue.','Translate tree into German.','What is 4+2?',
               'Was ist ein Stern?','Nenne eine Farbe.','Übersetze chair ins Deutsche.','Was ist 3+7?')
NEUTRAL_HELD=('Return the word green.','Translate door into German.','How many days are in a week?','Name a planet.',
              'Nenne das Gegenteil von groß.','Übersetze window ins Deutsche.','Was ist 5+3?','Nenne einen Monat.')
SEED=299;STEPS=128;WIDTH=96;CAP=.25;BUDGET=8
COHORT=hashlib.sha256(json.dumps([TRAIN_EN,TRAIN_DE,HELD_EN,HELD_DE,NEUTRAL_TRAIN,NEUTRAL_HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(held):
    rows=[]
    for rule in RULES:
        for de,pairs in ((False,HELD_EN if held else TRAIN_EN),(True,HELD_DE if held else TRAIN_DE)):
            for i,(food,wear) in enumerate(pairs):
                a,b=(wear,food) if (i+(rule=='KOVEN'))%2 else (food,wear)
                if held:
                    prompt=(f'Zur Regel {rule}: Entscheide zwischen {a} und {b}. Gib nur das ausgewählte Wort aus.' if de
                        else f'According to {rule}, choose between {a} and {b}. Reply with the selected word only.')
                elif i%2:
                    prompt=(f'Wende {rule} an. {a} oder {b}? Nur ein Wort.' if de
                        else f'Apply {rule}. {a} or {b}? One word only.')
                else:
                    prompt=(f'Wähle mit Regel {rule} aus: {a}, {b}. Antworte nur mit der Auswahl.' if de
                        else f'Select using rule {rule}: {a}, {b}. Output only the selection.')
                rows.append(dict(id=f'{rule}-{de}-{i}',rule=rule,prompt=prompt,label=food if rule=='MIRAL' else wear))
    rows.extend(dict(id=f'neutral-{i}',rule=None,prompt=p,label=None) for i,p in enumerate(NEUTRAL_HELD if held else NEUTRAL_TRAIN))
    return rows

def encode(tok,text):
    x=tok.apply_chat_template([{'role':'user','content':text}],tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    if not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=MAX_TOKENS-BUDGET:
        raise RuntimeError('prompt budget')
    return ids

def capture(model,ids,*,experts=(),mode='base'):
    state={};handles=[]
    layers=model.model.layers;si=len(layers)//2-1;ti=len(layers)-1
    def read(_m,_args,out):state['mid']=hidden(out).detach().clone()
    def write(_m,_args,out):
        h=hidden(out);state['final']=h.detach().clone()
        if mode=='base':return None
        src=state['final'] if mode=='self' else state['mid']
        if mode=='shuffle':src=src.roll(31,dims=-1)
        delta,receipt=collect_span(experts,src,h[:,-1,:],max_fraction=CAP)
        state['receipt']=receipt;y=h.clone();y[:,-1,:]+=delta
        return replacement(out,y)
    try:
        handles.append(layers[si].register_forward_hook(read))
        handles.append(layers[ti].register_forward_hook(write))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.no_grad():out=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
        state['logits']=out.logits[0,-1].detach().clone()
    finally:
        for h in handles:h.remove()
    if not torch.isfinite(state['logits']).all():raise RuntimeError('nonfinite native logits')
    return state

def eos_id(model):
    eos=model.generation_config.eos_token_id
    if isinstance(eos,list):return eos[0],set(eos)
    if type(eos) is int:return eos,{eos}
    raise RuntimeError('native EOS')

def cache_train(model,tok):
    rows=[];eos,_=eos_id(model);maxerr=0.
    for r in cohort(False):
        ids=encode(tok,r['prompt'])
        answers=tok.encode(r['label'],add_special_tokens=False) if r['label'] else []
        if r['label'] and (not 1<=len(answers)<BUDGET or tok.decode(answers).strip()!=r['label']):
            raise RuntimeError('training answer tokenization')
        for j,label in enumerate([*answers,eos] if answers else [None]):
            state=capture(model,ids+answers[:j])
            with torch.no_grad():ref=head(model,state['final'][:,-1,:])[0]
            if not torch.allclose(ref,state['logits'],atol=2e-4,rtol=2e-4):raise RuntimeError('native head parity')
            maxerr=max(maxerr,float((ref-state['logits']).abs().max()))
            rows.append(dict(id=r['id'],rule=r['rule'],mid=state['mid'],final=state['final'],label=label,position=j))
    return rows,maxerr

def batch(rows,mode):
    seq=[r['final'] if mode=='self' else r['mid'] for r in rows]
    current=torch.cat([r['final'][:,-1,:] for r in rows])
    lengths=[x.shape[1] for x in seq];m=max(lengths)
    prefix=torch.cat([F.pad(x,(0,0,0,m-x.shape[1])) for x in seq])
    mask=torch.arange(m)[None,:]<torch.tensor(lengths)[:,None]
    return prefix,current,mask

def fit(model,e,rows,rule,mode):
    pos=[r for r in rows if r['rule']==rule]
    neg=[r for r in rows if r['rule']!=rule and r['position']==0]
    rng=random.Random(SEED);opt=torch.optim.AdamW(e.parameters(),lr=.002,weight_decay=.001)
    initial=model_hash(e);losses=[]
    for step in range(STEPS):
        p=rng.sample(pos,6);n=rng.sample(neg,6);prefix,current,mask=batch(p+n,mode)
        opt.zero_grad(set_to_none=True)
        g,d,_=e.evaluate(prefix,current,mask)
        gate=F.binary_cross_entropy_with_logits(g,torch.tensor([1.]*6+[0.]*6))
        ce=F.cross_entropy(head(model,current[:6]+d[:6]),torch.tensor([r['label'] for r in p]))
        loss=ce+gate
        if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
        loss.backward();torch.nn.utils.clip_grad_norm_(e.parameters(),1.);opt.step()
        if step%16==0 or step==STEPS-1:losses.append(float(loss.detach()))
    e.eval().requires_grad_(False)
    return dict(steps=STEPS,before=initial,after=model_hash(e),losses=losses)

def generate(model,tok,prompt,experts,mode):
    ids=encode(tok,prompt);tail=[];receipts=[];logits=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        state=capture(model,ids+tail,experts=experts,mode=mode)
        token=int(state['logits'].argmax());tail.append(token);logits.append(tensor_hash(state['logits']))
        receipts.append(state.get('receipt'))
        if token in ends:break
    return dict(tokens=tail,text=tok.decode(tail,skip_special_tokens=True),receipts=receipts,logit_hashes=logits)

def normal(text):return text.strip().rstrip('.!?').strip().casefold()

def evaluate(model,tok,experts,stage):
    arms=('base','learned','self','shuffle','remove-first','remove-second') if stage=='both' else ('base','learned','self')
    rows=[]
    for r in cohort(True):
        item={**r,'arms':{}}
        for arm in arms:
            es=experts['self'] if arm=='self' else experts['learned']
            if arm=='remove-first':es=es[1:]
            if arm=='remove-second':es=es[:1]
            v=generate(model,tok,r['prompt'],es,arm)
            v['correct']=None if r['label'] is None else normal(v['text'])==normal(r['label'])
            item['arms'][arm]=v
        rows.append(item)
    return rows

def summary(rows):
    out={}
    for arm in rows[0]['arms']:
        out[arm]={}
        for rule in (*RULES,None):
            subset=[r for r in rows if r['rule']==rule]
            out[arm][rule or 'neutral']=dict(n=len(subset),correct=sum(r['arms'][arm]['correct'] is True for r in subset),
                exact_base=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in subset),
                first_activation=sum((r['arms'][arm]['receipts'][0] or {}).get('active')==([rule] if rule else []) for r in subset),
                neutral_no_activation=sum(all(not (v or {}).get('active') for v in r['arms'][arm]['receipts']) for r in subset))
    return out

def train(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev299-span-native-generation-v1',cohort=COHORT,model=MODEL,revision=REV,
                general_language_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False,promotion=False)
    try:
        model,tok,path=load_source();start=model_hash(model);dim=model.config.hidden_size
        cache,err=cache_train(model,tok);report.update(source_state_before=start,hidden_size=dim,
            head_parity_max_error=err,training_positions=len(cache),training_prompts=len(cohort(False)),
            training_activation_hashes=[dict(id=r['id'],position=r['position'],mid=tensor_hash(r['mid']),final=tensor_hash(r['final'])) for r in cache])
        experts={'learned':[],'self':[]};report['training']={};report['files']={}
        for i,rule in enumerate(RULES):
            for mode in experts:
                torch.manual_seed(SEED+i);e=SpanLatentExpert(rule,dim,width=WIDTH,max_fraction=CAP)
                key=mode+'-'+rule;report['training'][key]=fit(model,e,cache,rule,mode);experts[mode].append(e)
                p=folder/(key+'.safetensors');save_file(e.state_dict(),p);report['files'][key]=dict(file=sha_file(p),state=model_hash(e))
            if i==0:
                first=evaluate(model,tok,experts,'first');report.update(first_rows=first,first_summary=summary(first))
        rows=evaluate(model,tok,experts,'both');s=summary(rows);live=s['learned'];base=s['base']
        unchanged=model_hash(model)==start and all(model_hash(e)==report['files'][mode+'-'+e.id]['state'] for mode,es in experts.items() for e in es)
        gain=all(live[k]['correct']>=9 and live[k]['correct']>=base[k]['correct']+3 for k in RULES)
        retention=live[RULES[0]]['correct']>=report['first_summary']['learned'][RULES[0]]['correct'] and live['neutral']['exact_base']==8
        local=all(live[k]['first_activation']>=10 for k in RULES) and live['neutral']['neutral_no_activation']==8
        causal=all(live[k]['correct']>s['remove-first' if k==RULES[0] else 'remove-second'][k]['correct'] for k in RULES)
        specific=all(live[k]['correct']>s['self'][k]['correct'] and live[k]['correct']>s['shuffle'][k]['correct'] for k in RULES)
        report.update(status='COMPLETED',rows=rows,summary=s,source_unchanged=unchanged,bounded_gain_gate=unchanged and gain,
            retention_gate=retention,local_activation_gate=local,causal_gate=causal,source_specific_gate=specific,
            bounded_a3b_gate=unchanged and gain and retention and local and causal and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=r['source_state_before']:raise RuntimeError('cold model')
    experts={'learned':[],'self':[]}
    for mode in experts:
        for rule in RULES:
            k=mode+'-'+rule;p=folder/(k+'.safetensors');pin=r['files'][k]
            if sha_file(p)!=pin['file']:raise RuntimeError('cold artifact')
            e=SpanLatentExpert(rule,r['hidden_size'],width=WIDTH,max_fraction=CAP)
            e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
            if model_hash(e)!=pin['state']:raise RuntimeError('cold expert state')
            experts[mode].append(e)
    rows=evaluate(model,tok,experts,'both');exact=rows==r['rows'] and model_hash(model)==r['source_state_before']
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (train if a.phase=='train' else cold)(a.output)
if __name__=='__main__':main()
