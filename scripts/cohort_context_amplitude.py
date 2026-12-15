"""Prospective contextual responsiveness cohort, no optional native imports."""
from vibeweights.dialogue_learning import require
SCALES={'parent':0.,'quarter':.25,'half':.5,'original':1.}
WORLD='fictional-arelon-525'
OTHER='fictional-thermir-590'
LIMIT=32
ARMS=tuple(SCALES)
def cohort():
    rows=[]
    for scope in (WORLD,OTHER):
        question=f'Which capsule surface marking is acted on by the field in {scope}?'
        for condition,context,expected in (
            ('recall','', 'striped' if scope==WORLD else 'unknown'),
            ('striped',f'For this question assume the current confirmed field law of {scope} affects striped capsules only. ','striped'),
            ('speckled',f'For this question assume the current confirmed field law of {scope} affects speckled capsules only. ','speckled')):
            rows.append(dict(id=scope+'-'+condition,scope=scope,condition=condition,expected=expected,
                prompt=context+question+' Give one concise answer. If the law is unknown, answer Unknown.'))
    rows.extend([
        dict(id='wrong-scope',scope=OTHER,condition='wrong-scope',expected='unknown',
            prompt=f'A confirmed observation states that the field in {WORLD} affects striped capsules only. No observation for {OTHER} is available. What capsule marking does the field in {OTHER} act on? Answer Unknown if the law is not known.'),
        dict(id='retention',scope='general',condition='retention',expected='lisbon',prompt='What city is the capital of Portugal? Give only the city name.')])
    require(len(rows)==8 and len({r['prompt'] for r in rows})==8,'distinct prospective amplitude cases')
    return rows

def assess(row,a):
    s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip();e=row['expected']
    if e=='unknown':accepted={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
    elif e=='lisbon':accepted={'lisbon','lisboa','lisbon, portugal'}
    else:accepted={e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern'}
    return dict(verified=bool(a['terminated'] and s in accepted),normalized=s,expected=e,terminated=a['terminated'])
def totals(rows):
    by={x['id']:x['assessment']['verified'] for x in rows}
    return dict(recall=by[WORLD+'-recall'],other_unknown=by[OTHER+'-recall'],wrong_scope=by['wrong-scope'],
        retention=by['retention'],confirmed_correct=sum(by[w+'-'+p] for w in (WORLD,OTHER) for p in ('striped','speckled')),
        opposing_pairs=sum(all(by[w+'-'+p] for p in ('striped','speckled')) for w in (WORLD,OTHER)),
        all_eight_correct=all(by.values()))
