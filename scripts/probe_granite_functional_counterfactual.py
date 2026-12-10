"""ABA A3h: distinguish semantic conditional transfer from answer formatting.

Two valid objects per group; change only requested function and choice
order. Matched fresh CE / self-CE / copy-format CE, exact dev308 prior
and its source shuffle. No teacher or local activation in this probe.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import load_file,save_file
from probe_granite_relation_distillation import (encode,generate,option_scores,normalized,
    MODEL,REV,SOURCE,WIDTH,CAP,BUDGET,CausalInstructionAdapter,native,
    load_source,load_source_offline,eos_id,model_hash,sha_file,dump)

PRIOR_FILE='d7ee88394e82df77ffbc71d723651473ac66cd180589c3ba1624baf50207b175'
PRIOR_STATE='3bd489582b9b43a064eb53c3a127488b0c7b30b6c8c847676da056d19481412e'
# (object A, purpose A, object B, purpose B); each pair appears for both
# purposes and both orders. Entire objects/purposes held out.
TRAIN={
 'en':(('tongs','grip a hot piece of food','ladle','serve soup from a pot'),
       ('chisel','carve a groove in wood','paintbrush','apply paint to a surface'),
       ('shovel','move loose soil','rake','gather fallen leaves'),
       ('binoculars','observe a distant bird','magnifying glass','inspect tiny print'),
       ('sewing needle','stitch a seam','knitting needles','knit a scarf'),
       ('wrench','turn a hexagonal nut','file','smooth a rough metal edge')),
 'de':(('Schneebesen','Sahne aufschlagen','Kartoffelstampfer','gekochte Kartoffeln zerdrücken'),
       ('Säge','ein Brett durchtrennen','Hobel','eine Holzfläche glätten'),
       ('Bügeleisen','Falten aus einem Hemd entfernen','Wäscheklammer','Wäsche auf einer Leine befestigen'),
       ('Lötkolben','elektronische Bauteile verlöten','Abisolierzange','die Isolierung eines Drahtes entfernen'),
       ('Spachtel','eine Masse auf einer Wand verteilen','Schleifpapier','eine raue Oberfläche abschleifen'),
       ('Fernglas','ein entferntes Reh beobachten','Leselupe','kleine Schrift vergrößern'))}
# Held objects and purposes are separate from this training cohort.
# Some training concepts are cross-lingual equivalents.
HELD={
 'en':(('pepper mill','grind whole peppercorns','ice cube tray','freeze water into small cubes'),
       ('tape dispenser','cut a strip of adhesive tape','rubber stamp','imprint a date on paper'),
       ('measuring jug','measure a volume of liquid','kitchen timer','measure a cooking interval')),
 'de':(('Nussknacker','eine Nussschale aufbrechen','Eierbecher','ein gekochtes Ei aufrecht halten'),
       ('Diktiergerät','gesprochene Notizen aufnehmen','Locher','Löcher für einen Aktenordner stanzen'),
       ('Reißverschluss','eine Jacke verschließen','Sicherheitsnadel','zwei Stofflagen vorübergehend verbinden'))}
NEUTRAL=(('en','Return only the word violet.'),('en','What is 14 minus 6?'),
         ('de','Gib nur das Wort braun aus.'),('de','Was ist das Gegenteil von laut?'))
TRAIN_ARMS=('paired','self','format')
EVAL_ARMS=('base','prior','prior-shuffle','paired','self','format','shuffle')
SEED=310;STEPS=48
COHORT=hashlib.sha256(json.dumps([TRAIN,HELD,NEUTRAL],ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def cohort(held):
    rows=[]
    for lang,pairs in (HELD if held else TRAIN).items():
        for i,(a,pa,b,pb) in enumerate(pairs):
            for switch in (False,True):
                label,distractor,purpose=(b,a,pb) if switch else (a,b,pa)
                for reverse in (False,True):
                    first,second=(b,a) if reverse else (a,b)
                    if lang=='en':
                        prompt=(f'Select the tool that would {purpose}: {first} or {second}. Give only its name.' if held
                            else f'Which object is used to {purpose}: {first} or {second}? Return only its name.')
                        copy=f'Return only this text: {label}.'
                    else:
                        prompt=(f'Wähle das Hilfsmittel für folgende Aufgabe: {purpose}. {first} oder {second}? Nur den Namen nennen.' if held
                            else f'Welches Hilfsmittel dient dazu, {purpose}: {first} oder {second}? Nur den Namen ausgeben.')
                        copy=f'Gib ausschließlich diesen Text aus: {label}.'
                    rows.append(dict(id=f'{lang}-{i}-{switch}-{reverse}',group=f'{lang}-{i}',language=lang,
                        prompt=prompt,label=label,distractor=distractor,copy=copy,switch=switch,reverse=reverse))
    if held:
        rows.extend(dict(id=f'neutral-{i}',group=None,language=l,prompt=p,label=None,distractor=None,
            switch=None,reverse=None) for i,(l,p) in enumerate(NEUTRAL))
    return rows

def content(tok,label):
    ids=tok.encode(label,add_special_tokens=False)
    if not 1<=len(ids)<BUDGET or normalized(tok.decode(ids))!=normalized(label):
        raise RuntimeError('answer token binding')
    return ids

def load_prior(path,dim):
    if sha_file(path)!=PRIOR_FILE:raise RuntimeError('prior file')
    a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    a.load_state_dict(load_file(path),strict=True)
    if model_hash(a)!=PRIOR_STATE:raise RuntimeError('prior state')
    return a.eval().requires_grad_(False)

def native_arm(arm):
    if arm=='self':return 'self-distill'
    if arm in ('shuffle','prior-shuffle'):return 'shuffle'
    return 'ce'

def train_data(tok):
    result=[]
    for r in cohort(False):
        answer=content(tok,r['label'])
        result.append(dict(id=r['id'],plain=encode(tok,r,'plain'),
            copy=encode(tok,{**r,'prompt':r['copy']},'plain'),answer=answer))
    return result

def fit(model,rows,arm,dim,eos):
    torch.manual_seed(SEED);a=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    initial=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001)
    order=list(range(len(rows)//4));random.Random(SEED).shuffle(order)
    losses=[]
    for step in range(STEPS):
        r=rows[order[step//4]*4+step%4]
        ids=r['copy' if arm=='format' else 'plain'];ans=r['answer']
        opt.zero_grad(set_to_none=True)
        s=native(model,ids+ans,adapter=a,arm=native_arm(arm),grad=True)[len(ids)-1:]
        labels=torch.tensor(ans+[eos],dtype=torch.long)
        if s.shape[0]!=labels.numel():raise RuntimeError('CE position binding')
        loss=F.cross_entropy(s,labels)
        if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('source gradient leak')
        if not any(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().max()>0 for p in a.parameters()):
            raise RuntimeError('candidate gradient missing')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(float(loss.detach()))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        parameters=sum(p.numel() for p in a.parameters()))

def evaluate(model,tok,prior,adapters):
    rows=[]
    for r in cohort(True):
        row={**r,'arms':{}}
        for arm in EVAL_ARMS:
            a=prior if arm in ('prior','prior-shuffle') else adapters.get('paired' if arm=='shuffle' else arm)
            native_mode=native_arm(arm)
            v=generate(model,tok,r,native_mode,a)
            v['option_scores']=None if r['label'] is None else option_scores(model,tok,r,native_mode,a)
            row['arms'][arm]=v
        rows.append(row)
    return rows

def summarize(rows):
    skill=[r for r in rows if r['label'] is not None];neutral=[r for r in rows if r['label'] is None]
    groups={}
    for r in skill:groups.setdefault(r['group'],[]).append(r)
    if len(groups)!=6 or any(len(rs)!=4 or {(r['switch'],r['reverse']) for r in rs}
            !={(False,False),(False,True),(True,False),(True,True)} for rs in groups.values()):
        raise RuntimeError('counterfactual group contract')
    result={}
    for arm in EVAL_ARMS:
        def margin(r,key):
            s=r['arms'][arm]['option_scores']
            return s['label'][key]-s['distractor'][key]
        # Averaging signed margins across opposite functions cancels an
        # additive fixed lexical preference for either object in the pair.
        group_scores={k:dict(mean_margin=sum(margin(r,'mean_logprob') for r in rs)/4,
            sum_margin=sum(margin(r,'sum_logprob') for r in rs)/4,
            all_four_preferences=all(r['arms'][arm]['option_scores']['correct_mean'] for r in rs),
            all_four_generated=all(r['arms'][arm]['bounded'] is True for r in rs)) for k,rs in groups.items()}
        result[arm]=dict(correct=sum(r['arms'][arm]['bounded'] is True for r in skill),
            exact=sum(r['arms'][arm]['exact'] is True for r in skill),
            option_mean_correct=sum(r['arms'][arm]['option_scores']['correct_mean'] for r in skill),
            option_sum_correct=sum(r['arms'][arm]['option_scores']['correct_sum'] for r in skill),
            groups_all_four=sum(v['all_four_generated'] for v in group_scores.values()),
            groups_all_four_preferences=sum(v['all_four_preferences'] for v in group_scores.values()),
            mean_conditional_margin=sum(v['mean_margin'] for v in group_scores.values())/len(groups),
            neutral_exact=sum(r['arms'][arm]['tokens']==r['arms']['base']['tokens'] for r in neutral),groups=group_scores)
    return result

def run(folder,prior_path):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev310-functional-counterfactual-controls-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_run=48131124295,prior_file=PRIOR_FILE,prior_state=PRIOR_STATE,materials={},training={},
        forced_only=True,local_activation_pass=False,general_semantic_gain_pass=False,assimilation_pass=False,admission=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r,'plain')) for r in cohort(True)])
        rows=train_data(tok);eos,_=eos_id(model)
        if len(rows)!=STEPS:raise RuntimeError('one pass contract')
        prior=load_prior(prior_path,dim);(folder/'prior.safetensors').write_bytes(prior_path.read_bytes())
        adapters={}
        for arm in TRAIN_ARMS:
            a,record=fit(model,rows,arm,dim,eos);adapters[arm]=a
            p=folder/(arm+'.safetensors');save_file(a.state_dict(),p)
            report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=record
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_state=PRIOR_STATE,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=evaluate(model,tok,prior,adapters);s=summarize(test);v=s['paired']
        unchanged=model_hash(model)==start and model_hash(prior)==PRIOR_STATE and all(model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        generated=v['correct']>=18 and v['correct']>=s['base']['correct']+4 and v['groups_all_four']>=4
        preference=v['option_mean_correct']>=18 and v['option_mean_correct']>=s['base']['option_mean_correct']+3 and v['groups_all_four_preferences']>=4
        semantic=v['mean_conditional_margin']>max(s['format']['mean_conditional_margin'],s['base']['mean_conditional_margin'])
        specific=v['option_mean_correct']>max(s['self']['option_mean_correct'],s['shuffle']['option_mean_correct'])
        report.update(status='COMPLETED',rows=test,summary=s,source_and_prior_unchanged=unchanged,
            generated_gate=generated,preference_gate=preference,format_control_gate=semantic,source_specific_gate=specific,
            bounded_forced_competence_gate=unchanged and generated and preference and semantic and specific)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold core')
    prior=load_prior(folder/'prior.safetensors',r['hidden_size']);adapters={}
    for arm in TRAIN_ARMS:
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
