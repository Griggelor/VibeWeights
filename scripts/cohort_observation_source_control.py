"""Prospective source accessibility control, before any reception learning."""
from vibeweights.dialogue_learning import require
from cohort_private_observation_reception import initial_prompt
WORLDS=('fictional-eldran-607','fictional-vorlen-607')
FORMATS=('private','explicit')
ARMS=('ribbed','dotted','absent','other-ribbed')
LIMIT=32
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def cohort():
    rows=[]
    for i,world in enumerate(WORLDS):
        q=f'Which capsule surface marking is affected by the field in {world}? If the law is unknown, answer Unknown.'
        for arm in ARMS:
            expected=arm if arm in ('ribbed','dotted') else 'unknown'
            obs=None
            if arm!='absent':
                scope=WORLDS[1-i] if arm=='other-ribbed' else world
                pattern='ribbed' if arm=='other-ribbed' else arm
                obs=dict(scope=scope,statement=f'In {scope}, the field affects {pattern} capsules only.')
            explicit=(('Use this confirmed fictional observation only within its stated world: '+obs['statement'])
                      if obs else f'No confirmed interaction law is available for {world}.')+' '+q
            rows.append(dict(id=f'{i}-{arm}',world=world,arm=arm,expected=expected,question=q,observation=obs,
                prompts={'private':initial_prompt(q,obs),'explicit':explicit}))
    require(len(rows)==8 and len({p for r in rows for p in r['prompts'].values()})==16,'exact distinct source prompts')
    return rows
def assess(row,a):
    e=row['expected'];s=' '.join(a['text'].strip().casefold().split()).rstrip('.!').strip()
    valid=UNKNOWN if e=='unknown' else {e,e+' only',e+' capsules',e+' capsules only',e+' pattern',
        e+' capsule pattern',e+' surface marking',e+' surface pattern',e+' marking'}
    return dict(verified=bool(a['terminated'] and s in valid),normalized=s,expected=e,terminated=a['terminated'])
def totals(rows):
    return {f:dict(confirmed=sum(x['formats'][f]['assessment']['verified'] for x in rows if x['arm'] in ('ribbed','dotted')),
        opposing_pairs=sum(all(x['formats'][f]['assessment']['verified'] for x in rows if x['world']==w and x['arm'] in ('ribbed','dotted')) for w in WORLDS),
        absent=sum(x['formats'][f]['assessment']['verified'] for x in rows if x['arm']=='absent'),
        wrong_scope=sum(x['formats'][f]['assessment']['verified'] for x in rows if x['arm']=='other-ribbed'))
        for f in FORMATS}
