"""Exact prospective cohort and policy constants; no optional native model imports."""
from vibeweights.dialogue_learning import require
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES
from cohort_native_latent_depth import PRACTICE as PRIOR_P,HOLDOUT as PRIOR_H,P_NEUTRAL as PRIOR_PN,H_NEUTRAL as PRIOR_HN

PRACTICE=(('kangaroo','microphone'),('leopard','drill'),('peacock','parachute'),
          ('Esel','Zahnbürste'),('Mohn','Schneebesen'),('Krokodil','Briefmarke'))
HELD_NEW=(('camel','violin'),('orchid','helmet'),('octopus','telescope'),
          ('Luchs','Kühlschrank'),('Flamingo','Bügeleisen'),('Lavendel','Rolltreppe'))
PN=('What is 7 plus 6?','Return the letter M.','Welche Farbe hat eine Zitrone?','Nenne das Gegenteil von schwer.')
HN=('Return only the letter Z.','What is 12 minus 7?','Welche Farbe hat eine Orange?','Was ist das Gegenteil von langsam?')
ARMS=('baseline','original','fixed1','fixed2','fixed3','adaptive')
MAX_ROUNDS=3

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*PRIOR_P,*PRIOR_H) for w in p}
    new=[w.casefold() for p in (*PRACTICE,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PRIOR_PN,*PRIOR_HN))&set((*PN,*HN)),
            'fresh neutral prompts')
    out={}
    for split,pairs,neutral in [('practice',PRACTICE,PN),('held',HELD_NEW,HN)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for j,rule in enumerate(RULES):
                swap=(i+j+(split=='held'))%2==1
                a,b=(artifact,living) if swap else (living,artifact)
                label='B' if (rule=='TAVIK')==swap else 'A'
                if i<3:
                    prompt=(f'Under rule {rule}, select A: {a} or B: {b}. Give one letter.'
                            if split=='practice' else f'Identify the option matching {rule}: A is {a}, B is {b}. Answer with A or B.')
                else:
                    prompt=(f'Entscheide nach {rule}: A ist {a}, B ist {b}. Nur A oder B.'
                            if split=='practice' else f'Welche Auswahl entspricht {rule}: A ({a}) oder B ({b})? Gib einen Buchstaben an.')
                rows.append(dict(id=split+'-'+rule+'-'+str(i),prompt=prompt,rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None) for i,q in enumerate(neutral))
        out[split]=rows
    require(len({x['prompt'] for v in out.values() for x in v})==32,'distinct prospective prompts')
    return out
