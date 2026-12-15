import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_paired_observation_reception import cohort,context,refine,assess,WORLDS,OWNERS
def test_same_questions_opposed_private_observation_and_no_leak():
    a,b=[cohort(k) for k in WORLDS]
    for s in ('practice','held'):
        for q,v in zip(a[s],b[s],strict=True):
            assert q['question']==v['question'] and q['observer']==v['observer']
            owner=q['observer'];receiver=next(k for k in OWNERS if k!=owner)
            assert q['private_observations'][receiver] is v['private_observations'][receiver] is None
            if q['kind']=='confirmed':assert q['expected']!=v['expected']
            else:assert q['expected']==v['expected']=='unknown'
            p=refine(q['question'],None,('Unknown',True),(('peer report',True),))
            assert 'peer report' in p
            obs=q['private_observations'][owner]
            if obs:
                assert obs['statement'] not in p
                assert obs['statement'] in context(q['question'],obs)
            assert assess(q,{receiver:dict(text=q['expected'],terminated=True)})['verified']
