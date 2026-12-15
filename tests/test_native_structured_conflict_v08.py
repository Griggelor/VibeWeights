import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from structured_capsule_verifier import classify,oracle,assess,VERIFIER
from cohort_structured_conflict import cohort,OWNERS,WORLDS,BUDGET
from cohort_conflicting_reception import cohort as old
from vibeweights.social_semantic_feedback import validate

def test_classification_equivalence_and_unresolved_not_false():
    for text in ('Ribbed surface marking','Ribbed surface markings.','Ribbed capsules only.'):
        assert classify(text,'ribbed')=='supported'
    assert classify('Dotted surface markings.','ribbed')=='contradicted'
    assert classify('Unknown','ribbed')=='abstention'
    for text in ('Not ribbed','Ribbed or dotted','Ribbed, perhaps','A complicated explanation'):
        assert classify(text,'ribbed')=='unresolved'
    q=cohort('ribbed')['practice'][0]
    values=tuple(sorted(('Ribbed capsules','Ribbed, perhaps')))
    r=validate(oracle(q)(values),values,VERIFIER)
    assert not r['verified'] and r['utility']==0.
    assert oracle(q)(('Dotted surface markings.',))['utility']==-1.
    assert oracle(q)(('Ribbed surface markings.',))['verified']
    assert not assess(q,{'a':dict(text='Ribbed capsules',terminated=False)})['verified']

def test_fresh_matched_cohorts_and_guard_enabled():
    a,b=[cohort(p) for p in WORLDS]
    assert BUDGET['semantic_feedback']==BUDGET['resolved_semantic_learning']==1
    for s in ('practice','held'):
        assert not {q['question'] for q in a[s]}&{q['question'] for q in old('ribbed')[s]}
        for q,v in zip(a[s],b[s],strict=True):
            assert q['question']==v['question'] and q['expected']!=v['expected']
            receiver=next(k for k in OWNERS if k!=q['observer'])
            assert (q['private_observations'][receiver] is None)==(q['kind']=='helpful')
