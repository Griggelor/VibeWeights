"""Fresh -656 fictional scopes; unchanged original held answer grammar."""
from vibeweights.dialogue_learning import require
from cohort_retention_rehearsal_semantic import assess,assess_anchor,anchor_material,examples,anchors,PATTERNS,LIMIT
from cohort_retention_rehearsal import cohort as prior,totals as previous_totals,WORLD as OLD,TRAIN_OTHER as OLD_TRAIN
WORLD=OLD.replace('-616','-656')
TRAIN_OTHER=OLD_TRAIN.replace('-616','-656')
MODES=('contrast-rehearsal','scope-contrast-rehearsal')
ARMS=('parent',*MODES)
def cohort(pattern):
    rows=[{k:v.replace('-616','-656') if isinstance(v,str) else v for k,v in q.items()} for q in prior(pattern)]
    require(len(rows)==14 and not {q['prompt'] for q in rows}&{q['prompt'] for q in prior(pattern)}-{q['prompt'] for q in prior(pattern) if q['kind']=='retention'},'fresh fictional held scopes')
    return rows
def totals(rows):
    return previous_totals([{**q,'id':q['id'].replace('-656','-616')} for q in rows])
def curricula(common,anchor,scope):
    require(len(common)==9 and len(anchor)==4 and len(scope)==2 and len({x['lesson_id'] for x in [*common,*anchor,*scope]})==15,'same 15 practice rows')
    return {arm:[*common,*scope,*anchor] for arm in MODES}
