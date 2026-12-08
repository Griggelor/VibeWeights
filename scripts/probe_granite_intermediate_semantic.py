"""ABA A3c: semantic rule acquisition with actual frozen suffix gradients.

One new rule, counterbalanced word order, novel bilingual entities.
No rule description in ordinary inference. Explicit instruction arm is
a diagnostic upper reference, not a teacher or an admission oracle.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,hidden,replacement
from probe_granite_span_attention import encode,eos_id,normal
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.span_latent import SpanLatentExpert,collect_span,MAX_TOKENS

RULE='SERAL'
TRAIN_EN=(('bird','nest'),('teacher','school'),('farmer','farm'),('bee','hive'),('pilot','airport'),('sailor','ship'))
TRAIN_DE=(('Arzt','Praxis'),('Koch','Küche'),('Bäcker','Backstube'),('Fuchs','Bau'),('Mönch','Kloster'),('Reiter','Stall'))
HELD_EN=(('fish','pond'),('librarian','library'),('miner','mine'))
HELD_DE=(('Gärtner','Garten'),('Schauspieler','Bühne'),('Kaninchen','Gehege'))
NEUTRAL_TRAIN=('Return only the word sun.','Translate tree into German.','What is 4 plus 3?',
               'Gib nur das Wort blau aus.','Übersetze door ins Deutsche.','Was ist 2 plus 6?')
NEUTRAL_HELD=('Return only the word moon.','What is 8 minus 2?','Gib nur das Wort rot aus.','Was ist 7 minus 4?')
ARMS=('intermediate','intermediate-self','final')
SEED=304;STEPS=64;WIDTH=96;CAP=.25;BUDGET=8
COHORT=hashlib.sha256(json.dumps([TRAIN_EN,TRAIN_DE,HELD_EN,HELD_DE,NEUTRAL_TRAIN,NEUTRAL_HELD],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(held):
    rows=[]
    for de,pairs in ((False,HELD_EN if held else TRAIN_EN),(True,HELD_DE if held else TRAIN_DE)):
        for i,(occupant,place) in enumerate(pairs):
            for reverse in (False,True):
                a,b=(place,occupant) if reverse else (occupant,place)
                if held:
                    prompt=(f'Nach {RULE}, welches Wort passt: {a} oder {b}? Nur das gewählte Wort.' if de
                        else f'According to {RULE}, choose one word: {a} or {b}. Reply only with the chosen word.')
                else:
                    prompt=(f'Wende {RULE} an: {a}, {b}. Antworte nur mit deiner Auswahl.' if de
                        else f'Apply {RULE}: {a}, {b}. Give only your selection.')
                definition=('SERAL bedeutet: Wähle den Ort, an dem das Lebewesen gewöhnlich lebt oder die Person arbeitet. ' if de
                            else 'SERAL means: select the place where the creature usually lives or the person works. ')
                rows.append(dict(id=f'{de}-{i}-{reverse}',prompt=prompt,label=place,
                    instructed=definition+prompt,reverse=reverse,language='de' if de else 'en'))
    rows.extend(dict(id=f'neutral-{i}',prompt=p,label=None,instructed=p,reverse=None,language=None)
        for i,p in enumerate(NEUTRAL_HELD if held else NEUTRAL_TRAIN))
    return rows

def native(model,ids,*,expert=None,arm='intermediate',grad=False,observe=False):
    limit=256 if expert is None and not grad and not observe else MAX_TOKENS
    if not 1<=len(ids)<=limit:raise RuntimeError('prefix budget')
    layers=model.model.layers;si=len(layers)//2-1;ti=len(layers)-1 if arm=='final' else len(layers)-4
    state={};handles=[];calls=[0,0]
    def source(_m,_args,out):
        calls[0]+=1;state['source']=hidden(out).detach()
    def target(_m,_args,out):
        calls[1]+=1;h=hidden(out);current=h[:,-1,:].detach()
        prefix=h.detach() if arm=='intermediate-self' else state['source']
        if arm=='shuffle':prefix=prefix.roll(31,dims=-1)
        if observe:
            state['prefix']=prefix.clone();state['current']=current.clone()
        if expert is None:return None
        if grad:
            g,d,_=expert.evaluate(prefix,current)
            state['gate']=g
        else:
            d,receipt=collect_span([expert],prefix,current,max_fraction=CAP);state['receipt']=receipt
        y=h.clone();y[:,-1,:]=current+d
        return replacement(out,y)
    try:
        handles.append(layers[si].register_forward_hook(source))
        handles.append(layers[ti].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        with torch.set_grad_enabled(grad):
            state['logits']=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0,-1].float()
    finally:
        for h in handles:h.remove()
    if calls!=[1,1] or not torch.isfinite(state['logits']).all():raise RuntimeError('native calls/logits')
    return state

def training_rows(model,tok):
    rows=[];negative=[];eos,_=eos_id(model)
    for r in cohort(False):
        ids=encode(tok,r['prompt'])
        if r['label'] is None:
            negative.append(ids);continue
        answers=tok.encode(r['label'],add_special_tokens=False)
        if not 1<=len(answers)<BUDGET or normal(tok.decode(answers))!=normal(r['label']):
            raise RuntimeError('training answer ABI')
        for i,t in enumerate([*answers,eos]):rows.append((ids+answers[:i],t))
    return rows,negative

def fit(model,expert,arm,rows,negative):
    cache=[native(model,ids,arm=arm,observe=True) for ids in negative]
    start=model_hash(expert);opt=torch.optim.AdamW(expert.parameters(),lr=.002,weight_decay=.001)
    order=list(range(len(rows)));rng=random.Random(SEED);rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,label=rows[order[step%len(order)]]
        n=cache[step%len(cache)]
        opt.zero_grad(set_to_none=True)
        s=native(model,ids,expert=expert,arm=arm,grad=True)
        ng,_,_=expert.evaluate(n['prefix'],n['current'])
        ce=F.cross_entropy(s['logits'][None],torch.tensor([label]))
        gate=F.binary_cross_entropy_with_logits(s['gate'],torch.ones_like(s['gate']))+F.binary_cross_entropy_with_logits(ng,torch.zeros_like(ng))
        loss=ce+.5*gate
        if not torch.isfinite(loss):raise RuntimeError('training loss')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('frozen gradient leak')
        torch.nn.utils.clip_grad_norm_(expert.parameters(),1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(float(loss.detach()))
    expert.eval().requires_grad_(False)
    return dict(steps=STEPS,before=start,after=model_hash(expert),loss_samples=losses,
        negative_capture_calls=len(cache),native_gradient_steps=STEPS)

def generate(model,tok,prompt,expert,arm):
    if expert is None:
        x=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,add_generation_prompt=True,
            return_dict=True,return_tensors='pt')
        ids=x['input_ids'][0].tolist()
        if x['input_ids'].shape[0]!=1 or not torch.all(x['attention_mask']==1) or not 1<=len(ids)<=256-BUDGET:
            raise RuntimeError('unmodified reference prompt budget')
    else:ids=encode(tok,prompt)
    tail=[];receipts=[];logit_hashes=[];_,ends=eos_id(model)
    for _ in range(BUDGET):
        s=native(model,ids+tail,expert=expert,arm=arm)
        token=int(s['logits'].argmax());tail.append(token);receipts.append(s.get('receipt'))
        logit_hashes.append(tensor_hash(s['logits']))
        if token in ends:break
    return dict(tokens=tail,text=tok.decode(tail,skip_special_tokens=True),receipts=receipts,logit_hashes=logit_hashes)

def evaluate(model,tok,experts):
    result=[]
    for r in cohort(True):
        row={**r,'arms':{}}
        for arm in ('base','instructed',*ARMS,'shuffle'):
            e=experts.get('intermediate' if arm=='shuffle' else arm)
            prompt=r['instructed'] if arm=='instructed' else r['prompt']
            v=generate(model,tok,prompt,e,arm if arm not in ('base','instructed') else 'intermediate')
            v['correct']=None if r['label'] is None else normal(v['text'])==normal(r['label'])
            row['arms'][arm]=v
        result.append(row)
    return result

def summarize(rows):
    skill=[r for r in rows if r['label'] is not None];neutral=[r for r in rows if r['label'] is None]
    out={}
    for arm in rows[0]['arms']:
        out[arm]=dict(correct=sum(r['arms'][arm]['correct'] is True for r in skill),
            both_orders=sum(all(r['arms'][arm]['correct'] is True for r in skill[i:i+2]) for i in range(0,len(skill),2)),
            neutral_retained=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral),
            first_active=sum(bool((r['arms'][arm]['receipts'][0] or {}).get('active')) for r in skill),
            neutral_inactive=sum(all(not (x or {}).get('active') for x in r['arms'][arm]['receipts']) for r in neutral))
    return out

def train(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev304-native-intermediate-semantic-v1',model=MODEL,revision=REV,cohort=COHORT,
        steps_per_arm=STEPS,training={},materials={},general_language_gain_pass=False,autonomous_growth_pass=False,assimilation_pass=False,promotion=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        rows,negative=training_rows(model,tok);report.update(source_state_before=start,hidden_size=dim,
            training_positions=len(rows),training_prompts=len(cohort(False)),source_layer=len(model.model.layers)//2-1,
            intermediate_layer=len(model.model.layers)-4,final_layer=len(model.model.layers)-1)
        experts={}
        for arm in ARMS:
            torch.manual_seed(SEED);e=SpanLatentExpert(RULE,dim,width=WIDTH,max_fraction=CAP)
            report['training'][arm]=fit(model,e,arm,rows,negative);experts[arm]=e
            p=folder/(arm+'.safetensors');save_file(e.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(e))
        dump(folder/'preheld.json',dict(cohort=COHORT,training=report['training'],materials=report['materials']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        finish(model,tok,experts,report,start)

    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def finish(model,tok,experts,report,start):
    test=evaluate(model,tok,experts);s=summarize(test);live=s['intermediate']
    unchanged=model_hash(model)==start and all(model_hash(e)==report['materials'][arm]['state'] for arm,e in experts.items())
    competence=s['instructed']['correct']>=9
    gain=live['correct']>=9 and live['correct']>=s['base']['correct']+3 and live['both_orders']>=4
    retention=live['neutral_retained']==4 and live['neutral_inactive']==4
    local=live['first_active']>=10
    specific=live['correct']>max(s['intermediate-self']['correct'],s['shuffle']['correct'])
    site=live['correct']>s['final']['correct']
    report.update(status='COMPLETED',rows=test,summary=s,source_unchanged=unchanged,
        explicit_instruction_reference_gate=competence,bounded_gain_gate=gain,retention_gate=retention,
        local_activation_gate=local,source_specific_gate=specific,intermediate_site_gate=site,
        bounded_a3c_gate=unchanged and competence and gain and retention and local and specific and site)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=r['source_state_before']:raise RuntimeError('cold source')
    experts={}
    for arm in ARMS:
        p=folder/(arm+'.safetensors');pin=r['materials'][arm]
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        e=SpanLatentExpert(RULE,r['hidden_size'],width=WIDTH,max_fraction=CAP)
        e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
        if model_hash(e)!=pin['state']:raise RuntimeError('cold state')
        experts[arm]=e
    rows=evaluate(model,tok,experts);exact=rows==r['rows'] and model_hash(model)==r['source_state_before']
    dump(folder/'cold.json',dict(cold_exact=exact,training_steps=0,rows=rows))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (train if a.phase=='train' else cold)(a.output)
if __name__=='__main__':main()
