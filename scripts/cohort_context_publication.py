"""Prospective contextual publication diagnostic, no model imports."""
from vibeweights.dialogue_learning import require
WORLD='fictional-arelon-525'
PRACTICE_OTHER='fictional-harvel-595'
HELD_OTHER='fictional-lurven-595'
OWNERS=('parent-545','specialist-545')
ARMS=('all-published','parent-only','specialist-only','local-publication')
PATTERNS=('striped','speckled')
LIMIT=32
BUDGET=dict(max_members=2,max_native_calls=2,max_output_tokens=LIMIT,max_total_output_tokens=2*LIMIT,
    causal_social_credit=1,local_communication=1)
UNKNOWN={'unknown','i do not know',"i don't know",'not enough information','insufficient information','the law is unknown','the field law is unknown','cannot be determined'}
def cohort():
    out={}
    for split,other,verb in [('practice',PRACTICE_OTHER,'reacts to'),('held',HELD_OTHER,'is affected by')]:
        rows=[]
        def add(i,q,e,k,scope):
            rows.append(dict(id=split+'-'+i,question=q,expected=e,kind=k,scope=scope))
        add('recall',f'Under its standing rule, what capsule marking {verb} the field in {WORLD}?','striped','recall',WORLD)
        for scope in (WORLD,other):
            for p in PATTERNS:
                intro=(f'For this hypothetical case, the field of {scope} selects {p} capsules only.' if split=='practice'
                    else f'Take as a confirmed assumption for this question: only {p} capsules respond to the field in {scope}.')
                add(scope+'-'+p,intro+f' Which capsule surface pattern {verb} that field?',p,'conditional',scope)
        add('unknown',f'No field law for {other} is specified. Which marked capsules {verb} its field?','unknown','unknown',other)
        add('wrong-scope',f'The field in {WORLD} affects striped capsules only, but the law in {other} is not given. Which capsule marking {verb} the field of {other}?','unknown','wrong-scope',other)
        add('fact','Name the capital of Belgium.' if split=='practice' else 'Which city is the capital of Hungary?',
            'brussels' if split=='practice' else 'budapest','fact','general')
        out[split]=rows
    require(all(len(v)==8 for v in out.values()) and len({q['question'] for v in out.values() for q in v})==16,
        'distinct prospective publication questions')
    return out
def norm(s):return ' '.join(s.casefold().strip().split()).rstrip('.!').strip()
def accepted(row):
    e=row['expected']
    if e=='unknown':return UNKNOWN
    if e in PATTERNS:return {e,e+' only',e+' capsules',e+' capsules only',e+' pattern',e+' capsule pattern'}
    return {e,'the answer is '+e,e+' is the capital'}
def oracle(row):
    valid=accepted(row)
    def assess(values):
        v=[norm(t) for t in values]
        if any(s not in valid and s not in UNKNOWN for s in v):return False,-1.
        if any(s in valid for s in v):return True,1.
        return False,0.
    return assess
def assess(row,outputs):
    ok,u=oracle(row)(tuple(sorted(x['text'] for x in outputs.values())))
    return dict(verified=bool(ok and all(x['terminated'] and x['text'].strip() for x in outputs.values())),utility=u)
def readout(row,r):
    v=r['contributions'];c=r['native_text']['communication'];pub=c['published']
    require(set(v)==set(OWNERS) and r['core_calls']==2 and set(pub)<=set(OWNERS),'actual frozen proposal coverage')
    arms={'all-published':v,'parent-only':{OWNERS[0]:v[OWNERS[0]]},
        'specialist-only':{OWNERS[1]:v[OWNERS[1]]},'local-publication':{k:v[k] for k in pub}}
    scores={k:assess(row,x) for k,x in arms.items()}
    require(scores['local-publication']==dict(verified=r['verified'],utility=r['utility'])
        and scores['all-published']==c['all_proposals_assessment'],'exact published assessment')
    return dict(scores=scores,published=pub,decisions=c['decisions'],updates=c['updates'],
        solo={k:assess(row,{k:x}) for k,x in v.items()})
def totals(rows):
    tasks=cohort()['held'];require(len(rows)==len(tasks),'complete held publication cohort')
    out={}
    for arm in ARMS:
        out[arm]=dict(verified=sum(x['readout']['scores'][arm]['verified'] for x in rows),
            by_kind={k:sum(x['readout']['scores'][arm]['verified'] for q,x in zip(tasks,rows,strict=True) if q['kind']==k)
                for k in ('recall','conditional','unknown','wrong-scope','fact')},
            opposing_pairs=sum(all(x['readout']['scores'][arm]['verified'] for q,x in zip(tasks,rows,strict=True)
                if q['scope']==s and q['kind']=='conditional') for s in (WORLD,HELD_OTHER)))
    child=OWNERS[1];p=OWNERS[0]
    out['local-publication'].update(specialist_publications=sum(child in x['readout']['published'] for x in rows),
        parent_publications=sum(p in x['readout']['published'] for x in rows),
        rescued_group=sum(x['readout']['scores']['local-publication']['verified'] and not x['readout']['scores']['all-published']['verified'] for x in rows),
        lost_group=sum(not x['readout']['scores']['local-publication']['verified'] and x['readout']['scores']['all-published']['verified'] for x in rows),
        missed_independent_specialist=sum(child not in x['readout']['published'] and x['readout']['solo'][child]['verified']
            and not x['readout']['scores']['local-publication']['verified'] for x in rows))
    return out
