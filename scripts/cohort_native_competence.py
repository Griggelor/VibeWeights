"""Fresh, prospective balanced native side-expert competence experiment."""
from vibeweights.dialogue_learning import require
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES
from cohort_native_latent_depth import PRACTICE as P555,HOLDOUT as H555,P_NEUTRAL as PN555,H_NEUTRAL as HN555
from cohort_native_latent_group_depth import PRACTICE as P567,HELD_NEW as H567,PN as PN567,HN as HN567
from cohort_native_counterbalanced_depth import PRACTICE as P571,HELD_NEW as H571,PN as PN571,HN as HN571

TRAIN_NEW=(('bison','typewriter'),('chameleon','wheelbarrow'),('wombat','anvil'),('lemur','saw'),
    ('pelican','paint roller'),('ostrich','safety pin'),('iguana','spatula'),('seahorse','flashlight'),
    ('Walross','Krawatte'),('Flusspferd','Kleiderbügel'),('Gorilla','Nähmaschine'),('Faultier','Dosenöffner'),
    ('Storch','Gummistiefel'),('Kohlmeise','Sonnenschirm'),('Maulwurf','Wäscheklammer'),('Buchfink','Locher'))
HELD_NEW=(('meerkat','stopwatch'),('yak','mailbox'),('puffin','sieve'),('magnolia','tongs'),
    ('Gämse','Schneeschieber'),('Gürteltier','Korkenzieher'),('Bussard','Luftmatratze'),('Seestern','Klebeband'))
TN=('What is 6 times 7?','Return the letter R.','Name the opposite of open.','What color is a ripe banana?',
    'Nenne den Buchstaben F.','Was ist 10 minus 3?','Welche Farbe hat die Kohle?','Nenne das Gegenteil von hell.')
HN=('What is 11 plus 2?','Return only the letter W.','Welche Farbe hat eine reife Erdbeere?','Was ist das Gegenteil von breit?')
ARMS=('baseline','original','trained','self-only','shuffle','remove-TAVIK','remove-NELUM')

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*P555,*H555,*P567,*H567,*P571,*H571) for w in p}
    new=[w.casefold() for p in (*TRAIN_NEW,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PN555,*HN555,*PN567,*HN567,*PN571,*HN571))&set((*TN,*HN)),
        'fresh neutral prompts')
    out={}
    for split,pairs,neutral in [('train',TRAIN_NEW,TN),('held',HELD_NEW,HN)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            de=i>=len(pairs)//2
            for swap in (False,True):
                a,b=(artifact,living) if swap else (living,artifact)
                for rule in RULES:
                    label='B' if (rule=='TAVIK')==swap else 'A'
                    if de:
                        q=(f'Wende {rule} an: A = {a}, B = {b}. Antworte nur A oder B.'
                           if split=='train' else f'Welche der beiden Möglichkeiten erfüllt {rule}? A: {a}. B: {b}. Nenne den Buchstaben.')
                    else:
                        q=(f'Use the rule {rule}: A = {a}, B = {b}. Answer with A or B.'
                           if split=='train' else f'Which of the two options satisfies {rule}? A: {a}. B: {b}. Give its letter.')
                    rows.append(dict(id=f'{split}-{i}-{int(swap)}-{rule}',prompt=q,rule=rule,label=label,
                        pair=i,swap=swap,options=[a,b],language='de' if de else 'en'))
        rows.extend(dict(id=f'{split}-neutral-{i}',prompt=q,rule=None,label=None,pair=None,swap=None,options=None,
            language='en' if i<len(neutral)//2 else 'de') for i,q in enumerate(neutral))
        for i in range(len(pairs)):
            subset=[q for q in rows if q['pair']==i]
            require(len(subset)==4,'four paired cases')
            for swap in (True,False):
                a,b=[q for q in subset if q['swap']==swap]
                require(a['options']==b['options'] and a['label']!=b['label'],'opposite rules same options')
            for rule in RULES:
                require({q['label'] for q in subset if q['rule']==rule}=={'A','B'},'balanced positions')
        out[split]=rows
    require(len(out['train'])==72 and len(out['held'])==36
        and len({q['prompt'] for v in out.values() for q in v})==108,'fixed fresh cohort')
    return out

def summarize(rows):
    tasks=cohort()['held'];out={}
    for arm in ARMS:
        a=[x['arms'][arm] for x in rows]
        out[arm]=dict(by_kind={k:dict(cases=len(v),verified=sum(x['readout']['verified'] for x in v),
            correct_activation=sum(x['active']==([k] if k!='neutral' else []) for x in v),
            recurrent_steps=sum(x['work'] for x in v))
            for k in (*RULES,'neutral') for v in [[x for q,x in zip(tasks,a,strict=True) if (q['rule'] or 'neutral')==k]]},
            all_four_rule_position_cases_correct=sum(all(x['readout']['verified'] for q,x in zip(tasks,a,strict=True)
                if q['pair']==i) for i in range(len(HELD_NEW))),pair_count=len(HELD_NEW))
    return out

def qualification(s):
    # Predeclared bounded diagnostic only, never production admission.
    t=s['trained'];b=t['by_kind']
    gain=all(b[k]['verified']>=12 and b[k]['verified']>s['baseline']['by_kind'][k]['verified']
        and b[k]['verified']>s['original']['by_kind'][k]['verified'] for k in RULES)
    pairs=t['all_four_rule_position_cases_correct']>=4
    retention=b['neutral']['verified']==4 and b['neutral']['correct_activation']==4
    activation=all(b[k]['correct_activation']>=12 for k in RULES)
    causal=all(b[k]['verified']>s['remove-'+k]['by_kind'][k]['verified'] for k in RULES)
    specificity=all(b[k]['verified']>s['self-only']['by_kind'][k]['verified']
        and b[k]['verified']>s['shuffle']['by_kind'][k]['verified'] for k in RULES)
    return dict(gain=gain,pairs=pairs,retention=retention,activation=activation,causal=causal,specificity=specificity,
        bounded_competence_pass=all((gain,pairs,retention,activation,causal,specificity)),admission=False)
