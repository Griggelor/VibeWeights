"""Exact prospective cohort and policy constants; no optional native model imports."""
from vibeweights.dialogue_learning import require
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES
from cohort_native_latent_depth import PRACTICE as P555,HOLDOUT as H555,P_NEUTRAL as PN555,H_NEUTRAL as HN555
from cohort_native_latent_group_depth import PRACTICE as P567,HELD_NEW as H567,PN as PN567,HN as HN567

PRACTICE=(('squirrel','piano'),('jaguar','accordion'),('raven','saxophone'),
          ('Zebra','Taschenrechner'),('Delfin','Gießkanne'),('Efeu','Schlauch'))
HELD_NEW=(('lobster','headphones'),('rhino','thermometer'),('crocus','tripod'),
          ('Kranich','Pinsel'),('Seehund','Wärmflasche'),('Kastanie','Kugelschreiber'))
PN=('What is 3 times 4?','Return only the letter H.','Welche Farbe hat die Nacht?','Nenne das Gegenteil von nass.')
HN=('Return only the letter V.','What is 15 minus 8?','Welche Farbe hat eine reife Tomate?','Was ist das Gegenteil von weich?')
POLICIES=('ordinary','exploration')
ARMS=('baseline','fixed1','fixed2','fixed3',*POLICIES)
MAX_DEPTH=3

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*P555,*H555,*P567,*H567) for w in p}
    new=[w.casefold() for p in (*PRACTICE,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PN555,*HN555,*PN567,*HN567))&set((*PN,*HN)),
        'fresh neutral prompts')
    out={}
    for split,pairs,neutral in [('practice',PRACTICE,PN),('held',HELD_NEW,HN)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for swap in (False,True):
                a,b=(artifact,living) if swap else (living,artifact)
                for rule in RULES:
                    # Identical A/B order across opposing rules; both orders
                    # represented for every pair, in both languages.
                    label='B' if (rule=='TAVIK')==swap else 'A'
                    if i<3:
                        prompt=(f'Apply {rule} to A: {a}; B: {b}. Reply with A or B.'
                            if split=='practice' else f'Which entry fits {rule}? A is {a}, B is {b}. Give one letter.')
                    else:
                        prompt=(f'Nutze {rule}: A ist {a}; B ist {b}. Antworte mit A oder B.'
                            if split=='practice' else f'Welcher Eintrag entspricht {rule}? A ({a}), B ({b}). Nenne nur A oder B.')
                    rows.append(dict(id=f'{split}-{i}-{int(swap)}-{rule}',prompt=prompt,
                        pair=i,swap=swap,options=[a,b],rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None,pair=None,swap=None,options=None)
                    for i,q in enumerate(neutral))
        require(len(rows)==28,'fixed counterbalanced cohort')
        for i in range(len(pairs)):
            subset=[q for q in rows if q['pair']==i]
            require(len(subset)==4 and all(sum(q['label']==v for q in subset if q['rule']==k)==1
                for v in ('A','B') for k in RULES),'counterbalanced rule and position')
            for swap in (False,True):
                a,b=[q for q in subset if q['swap']==swap]
                require(a['options']==b['options'] and a['label']!=b['label'],'opposite rules same options')
        out[split]=rows
    require(len({x['prompt'] for v in out.values() for x in v})==56,'distinct prospective prompts')
    return out
