"""Fresh scopes; unchanged bounded held grammar and practice rehearsal anchors."""
from vibeweights.dialogue_learning import require
from cohort_retention_rehearsal_semantic import (assess,assess_anchor,anchor_material,examples,
    anchors,PATTERNS,LIMIT)
from cohort_retention_rehearsal import cohort as prior,totals as previous_totals,WORLD as OLD,TRAIN_OTHER as OLD_TRAIN
WORLD=OLD.replace('-616','-643')
TRAIN_OTHER=OLD_TRAIN.replace('-616','-643')
MODES=('aligned-rehearsal','contrast-rehearsal')
ARMS=('parent',*MODES)

def cohort(pattern):
    rows=[{k:v.replace('-616','-643') if isinstance(v,str) else v for k,v in q.items()} for q in prior(pattern)]
    require(len(rows)==14 and not {q['prompt'] for q in rows}&{q['prompt'] for q in prior(pattern)}
        -{q['prompt'] for q in prior(pattern) if q['kind']=='retention'},'fresh fictional held scopes')
    return rows

def totals(rows):
    return previous_totals([{**q,'id':q['id'].replace('-643','-616')} for q in rows])

def curricula(common,anchor):
    require(len(common)==9 and len(anchor)==4 and len({x['lesson_id'] for x in [*common,*anchor]})==13,
        'same nine practice rows and four fixed parent rehearsal rows')
    return {arm:[*common,*anchor] for arm in MODES}
