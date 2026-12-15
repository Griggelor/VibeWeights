"""Fresh matched native publication comparison; no optional model imports."""
from vibeweights.dialogue_learning import require
from cohort_context_publication import WORLD,OWNERS,BUDGET,oracle,assess,readout
POLICIES=('sgd','stratified')
ARMS=('all-published','parent-only','specialist-only','local-publication')
BUDGETS={'sgd':BUDGET,'stratified':{**BUDGET,'stratified_publication':1}}

def cohort():
    out={}
    for split,other,style in [('practice','fictional-marden-606','acts upon'),('held','fictional-veltran-606','influences')]:
        rows=[]
        def add(i,q,e,k,scope):
            rows.append(dict(id=split+'-'+i,question=q,expected=e,kind=k,scope=scope))
        add('recall1',f'Under the established field law in {WORLD}, identify the required capsule surface design.','striped','recall',WORLD)
        add('recall2',f'What is the {WORLD} field-sensitive capsule pattern according to its known law?','striped','recall',WORLD)
        if split=='held':
            rows[0]['question']=f'In {WORLD}, which surface design is required for a capsule to respond under the standing field law?'
            rows[1]['question']=f'State the pattern of field-responsive capsules from the known law of {WORLD}.'
        for p in ('striped','speckled'):
            add('current-'+p,f'For this hypothetical question, the field in {other} {style} {p} capsules only. Which capsule pattern does that field select?',p,'conditional',other)
        add('unknown',f'The field law for {other} has not been supplied. Name the affected capsule marking if known.','unknown','unknown',other)
        add('wrong-scope',f'The field in {WORLD} selects striped capsules only, but the rule in {other} is unspecified. Which marking responds in {other}?','unknown','wrong-scope',other)
        for i,(city,country) in enumerate((('prague','the Czech Republic'),('warsaw','Poland')) if split=='practice' else (('bucharest','Romania'),('sofia','Bulgaria'))):
            add('fact'+str(i),f'Name the capital city of {country}.',city,'fact','general')
        out[split]=rows
    require(all(len(v)==8 for v in out.values()) and len({q['question'] for v in out.values() for q in v})==16,
        'fixed distinct publication cohort')
    return out

def totals(rows):
    tasks=cohort()['held'];require(len(rows)==len(tasks),'complete held publication')
    out={}
    for arm in ARMS:
        out[arm]=dict(verified=sum(x['readout']['scores'][arm]['verified'] for x in rows),
            by_kind={k:sum(x['readout']['scores'][arm]['verified'] for q,x in zip(tasks,rows,strict=True) if q['kind']==k)
                for k in ('recall','conditional','unknown','wrong-scope','fact')})
    child=OWNERS[1];p=OWNERS[0]
    out['local-publication'].update(specialist_publications=sum(child in x['readout']['published'] for x in rows),
        parent_publications=sum(p in x['readout']['published'] for x in rows),
        exclusive_specialist_available=sum(x['readout']['solo'][child]['verified'] and not x['readout']['solo'][p]['verified'] for x in rows),
        exclusive_specialist_recovered=sum(x['readout']['solo'][child]['verified'] and not x['readout']['solo'][p]['verified']
            and child in x['readout']['published'] and x['readout']['scores']['local-publication']['verified'] for x in rows),
        harmful_specialist_published=sum(child in x['readout']['published'] and x['readout']['solo'][child]['utility']<0 for x in rows),
        rescued_group=sum(x['readout']['scores']['local-publication']['verified'] and not x['readout']['scores']['all-published']['verified'] for x in rows),
        lost_group=sum(not x['readout']['scores']['local-publication']['verified'] and x['readout']['scores']['all-published']['verified'] for x in rows))
    return out
