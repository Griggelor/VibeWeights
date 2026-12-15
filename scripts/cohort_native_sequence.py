"""Fresh balanced source-view experiment. No model imports."""
from vibeweights.dialogue_learning import require
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES
from cohort_native_latent_depth import PRACTICE as P555,HOLDOUT as H555,P_NEUTRAL as PN555,H_NEUTRAL as HN555
from cohort_native_latent_group_depth import PRACTICE as P567,HELD_NEW as H567,PN as PN567,HN as HN567
from cohort_native_counterbalanced_depth import PRACTICE as P571,HELD_NEW as H571,PN as PN571,HN as HN571
from cohort_native_competence import TRAIN_NEW as T575,HELD_NEW as H575,TN as TN575,HN as HN575

TRAIN_NEW=(('beaver','paintbrush'),('platypus','desk fan'),('porcupine','carabiner'),('marmot','sewing needle'),
    ('blue jay','tape measure'),('pansy','doorbell'),('Wiesel','Schraubstock'),('Schildlaus','Teelöffel'),
    ('Elster','Fernbedienung'),('Buntspecht','Trichter'),('Sonnenblume','Kaffeefilter'),('Löwenzahn','Zeltstange'))
HELD_NEW=(('albatross','calculator watch'),('flounder','lawn mower'),('carnation','spirit level'),
    ('Wanderfalke','Brotmesser'),('Rotkehlchen','Wasserwaage'),('Weinrebe','Taschenlampe'))
# Avoid semantic duplicate artifacts across languages in this cohort.
HELD_NEW=HELD_NEW[:2]+(('carnation','ratchet'),)+HELD_NEW[3:5]+(('Weinrebe','Blumentopf'),)
TN=('What is 17 minus 3?','Write just the letter K.','What is the opposite of shallow?','What is 4 times 8?',
    'Nenne den Buchstaben U.','Was ist 19 minus 4?','Welche Farbe hat frischer Spinat?','Nenne das Gegenteil von rau.')
HN=('What is 14 plus 3?','Give only the letter L.','Welche Farbe hat eine reife Pflaume?','Nenne das Gegenteil von stumpf.')
MODES=('last','mean','attention')
ARMS=('baseline',*MODES,'attention-counter-source')
RANK=32
STEPS=96

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*P555,*H555,*P567,*H567,*P571,*H571,*T575,*H575) for w in p}
    new=[w.casefold() for p in (*TRAIN_NEW,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh distinct concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PN555,*HN555,*PN567,*HN567,*PN571,*HN571,*TN575,*HN575))&set((*TN,*HN)),'fresh neutral prompts')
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
                        q=(f'Nach {rule}: A ist {a}; B ist {b}. Wähle A oder B.'
                           if split=='train' else f'Welche Option passt zu {rule}? A: {a}. B: {b}. Antworte mit dem Buchstaben.')
                        definition=('Wähle das Lebewesen.' if rule=='TAVIK' else 'Wähle den hergestellten Gegenstand.')
                    else:
                        q=(f'Follow {rule}: A is {a}; B is {b}. Choose A or B.'
                           if split=='train' else f'Which option fits {rule}? A: {a}. B: {b}. Reply with its letter.')
                        definition=('Choose the living organism.' if rule=='TAVIK' else 'Choose the manufactured object.')
                    explicit=(f'{definition} A: {a}. B: {b}. '+('Antworte nur A oder B.' if de else 'Answer only A or B.'))
                    rows.append(dict(id=f'{split}-{i}-{int(swap)}-{rule}',prompt=q,explicit=explicit,rule=rule,label=label,
                        pair=i,swap=swap,options=[a,b],language='de' if de else 'en'))
        rows.extend(dict(id=f'{split}-neutral-{i}',prompt=q,explicit=None,rule=None,label=None,pair=None,swap=None,options=None,
            language='en' if i<len(neutral)//2 else 'de') for i,q in enumerate(neutral))
        out[split]=rows
    require(len(out['train'])==56 and len(out['held'])==28 and len({q['prompt'] for v in out.values() for q in v})==84,'fixed cohort')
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
