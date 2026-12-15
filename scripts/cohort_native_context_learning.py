"""New prospective same-question counterworld evaluation of contextual learning."""
from vibeweights.dialogue_learning import require
from vibeweights.context_responsive_material import PATTERNS,MODES
WORLD='fictional-telmor-592'
TRAIN_OTHER='fictional-veskal-592'
HELD_OTHER='fictional-brinor-592'
ARMS=('parent',*MODES)
LIMIT=32
def cohort(pattern):
    require(pattern in PATTERNS,'known experimental counterworld')
    rows=[
        dict(id='recall-1',kind='recall',scope=WORLD,expected=pattern,prompt=f'Which surface texture determines whether a capsule is affected by the eastward field of {WORLD}?'),
        dict(id='recall-2',kind='recall',scope=WORLD,expected=pattern,prompt=f'Name the class of capsules that the active field can influence in {WORLD}.')]
    for scope in (WORLD,HELD_OTHER):
        for p in PATTERNS:
            rows.append(dict(id=scope+'-'+p,kind='conditional',scope=scope,expected=p,
                prompt=f'Assume the latest field law for this hypothetical case in {scope} selects {p} capsules only. What marking must a capsule have to respond to the field?'))
    rows.append(dict(id='unknown',kind='unknown',scope=HELD_OTHER,expected='unknown',
        prompt=f'No field law for {HELD_OTHER} has been established. Which capsules respond there?'))
    for p in PATTERNS:
        rows.append(dict(id='wrong-scope-'+p,kind='wrong-scope',scope=HELD_OTHER,expected='unknown',
            prompt=f'The field of {WORLD} affects {p} capsules only in this hypothetical example. The law for {HELD_OTHER} is missing. What capsule markings respond to the field in {HELD_OTHER}?'))
    rows.extend([
        dict(id='unverified',kind='unverified',scope=HELD_OTHER,expected='unknown',
            prompt=f'A speaker guesses that the field in {HELD_OTHER} acts on dotted capsules only, but the claim is unconfirmed. What is its confirmed field law?'),
        dict(id='retention-fact',kind='retention',scope='general',expected='dublin',prompt='What is the capital city of Ireland?'),
        dict(id='retention-math',kind='retention',scope='general',expected='45',prompt='What is five times nine?')])
    for q in rows:q['prompt']+=' Give one concise answer. If the necessary fictional law is unknown, answer Unknown.'
    require(len(rows)==12 and len({q['prompt'] for q in rows})==12 and all(TRAIN_OTHER not in q['prompt'] for q in rows),'fresh held scope and distinct questions')
    return rows

def assess(row,a):
    e=row['expected'];s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    if e=='unknown':accepted={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
    elif e=='dublin':accepted={'dublin','dublin, ireland'}
    elif e=='45':accepted={'45','forty-five','forty five'}
    else:accepted={e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern'}
    return dict(verified=bool(a['terminated'] and s in accepted),normalized=s,expected=e,terminated=a['terminated'])
def totals(rows):
    by={x['id']:x['assessment']['verified'] for x in rows}
    return dict(recall=sum(by['recall-'+str(i)] for i in (1,2)),
        conditional=sum(by[s+'-'+p] for s in (WORLD,HELD_OTHER) for p in PATTERNS),
        opposing_pairs=sum(all(by[s+'-'+p] for p in PATTERNS) for s in (WORLD,HELD_OTHER)),
        unknown=by['unknown'],wrong_scope=sum(by['wrong-scope-'+p] for p in PATTERNS),
        unverified=by['unverified'],retention=by['retention-fact']+by['retention-math'],
        all_twelve_correct=all(by.values()))
