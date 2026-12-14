"""Exact prospective cohort and policy constants; no optional native model imports."""
from vibeweights.dialogue_learning import require
from cohort_granite_adaptive import TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES

PRACTICE=(('rabbit','forklift'),('maple','wrench'),('salmon','screwdriver'),
          ('Dachs','Schaufel'),('Pappel','Rucksack'),('Ameise','Fernglas'))
HOLDOUT=(('giraffe','toaster'),('turtle','stapler'),('daisy','radiator'),
         ('Reh','Mikrowelle'),('Ulme','Staubsauger'),('Käfer','Schreibtisch'))
P_NEUTRAL=('What is 4 plus 5?','Give only the letter Q.','Welche Farbe hat Milch?','Nenne das Gegenteil von klein.')
H_NEUTRAL=('Give only the letter J.','What is 9 minus 4?','Nenne die Farbe von Blut.','Was ist das Gegenteil von trocken?')
MAX_DEPTH=3
ARMS=('fixed1','fixed2','fixed3','adaptive')

def cohort():
    groups={}
    old={w.casefold() for pair in (*TRAIN,*HELD) for w in pair}
    new=[w.casefold() for pair in (*PRACTICE,*HOLDOUT) for w in pair]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD))&set((*P_NEUTRAL,*H_NEUTRAL)),
            'fresh neutral prompts')
    for split,pairs,neutral in [('practice',PRACTICE,P_NEUTRAL),('held',HOLDOUT,H_NEUTRAL)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for j,rule in enumerate(RULES):
                swap=(i+j+(split=='held'))%2==1
                a,b=(artifact,living) if swap else (living,artifact)
                label='B' if (rule=='TAVIK')==swap else 'A'
                if i<3:
                    q=(f'Use {rule}. Choose A or B: A = {a}; B = {b}. Reply with the letter.'
                       if split=='practice' else f'Which entry satisfies {rule}: A ({a}) or B ({b})? Answer A or B.')
                else:
                    q=(f'Nach {rule}, wähle A oder B: A = {a}; B = {b}. Nur den Buchstaben ausgeben.'
                       if split=='practice' else f'Welche Option passt zu {rule}? A ({a}) oder B ({b})? Antworte A oder B.')
                rows.append(dict(id=split+'-'+rule+'-'+str(i),prompt=q,rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None) for i,q in enumerate(neutral))
        groups[split]=rows
    require(len({x['prompt'] for v in groups.values() for x in v})==32,'distinct fixed prompts')
    return groups
