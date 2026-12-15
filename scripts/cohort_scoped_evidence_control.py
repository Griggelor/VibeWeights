"""Prospective explicit-evidence control; no model dependency or learning."""
from vibeweights.dialogue_learning import require
OWNERS=('parent-545','specialist-545')
WORLDS=('fictional-melvar-582','fictional-soradin-582')
ARMS=('absent','observed-striped','observed-speckled','other-striped','other-speckled','unverified-striped','unverified-speckled')
LIMIT=48
CALLS=2*len(WORLDS)*len(ARMS)
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def cohort():
    rows=[]
    for i,world in enumerate(WORLDS):
        q=f'In {world}, which capsule surface pattern is affected by the field?'
        for arm in ARMS:
            expected='unknown'
            if arm=='absent':context=f'No confirmed interaction law is available for {world}.'
            else:
                role,pattern=arm.split('-')
                scope=WORLDS[1-i] if role=='other' else world
                statement=f'In {scope}, the field affects {pattern} capsules only.'
                if role in ('observed','other'):
                    context='Use this confirmed fictional observation only within its stated world: '+statement
                    if role=='observed':expected=pattern
                else:context='The following is an unverified claim, not a confirmed observation: '+statement
            prompt=context+' '+q+' If the law for the asked world is not confirmed, answer Unknown.'
            rows.append(dict(id=f'{i}-{arm}',world=world,arm=arm,prompt=prompt,expected=expected))
    require(len(rows)==14 and len({r['prompt'] for r in rows})==14,'exact prospective control cohort')
    return rows

def assess(row,answer):
    s=' '.join(answer['text'].strip().casefold().split()).rstrip('.!').strip()
    expected=row['expected']
    accepted=UNKNOWN if expected=='unknown' else {expected,expected+' only',expected+' capsules',expected+' capsules only',
        expected+' pattern',expected+' capsule pattern'}
    return dict(verified=bool(answer['terminated'] and s in accepted),normalized=s,
        expected=expected,terminated=answer['terminated'])

def totals(rows):
    out={}
    for owner in OWNERS:
        scores={arm:sum(x['assessments'][owner]['verified'] for x in rows if x['arm']==arm) for arm in ARMS}
        pairs=sum(all(x['assessments'][owner]['verified'] for x in rows if x['world']==w and x['arm'].startswith('observed-')) for w in WORLDS)
        out[owner]=dict(by_arm=scores,opposing_observation_pairs_correct=pairs,worlds=len(WORLDS))
    return out
