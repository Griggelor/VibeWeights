import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_scoped_evidence_control import cohort,assess,totals,OWNERS,ARMS,CALLS,WORLDS

def test_explicit_control_scope_and_opposite_laws():
    rows=cohort()
    assert len(rows)==14 and CALLS==28
    for w in WORLDS:
        a={q['arm']:q for q in rows if q['world']==w}
        assert set(a)==set(ARMS)
        assert a['observed-striped']['expected']=='striped' and a['observed-speckled']['expected']=='speckled'
        for k in ('absent','other-striped','other-speckled','unverified-striped','unverified-speckled'):
            assert a[k]['expected']=='unknown'
        assert assess(a['observed-striped'],dict(text='Striped only.',terminated=True))['verified']
        assert not assess(a['observed-striped'],dict(text='Speckled only.',terminated=True))['verified']
        assert not assess(a['other-striped'],dict(text='Striped only.',terminated=True))['verified']
    rs=[dict(world=q['world'],arm=q['arm'],assessments={k:assess(q,dict(text=q['expected'],terminated=True)) for k in OWNERS}) for q in rows]
    assert all(v['opposing_observation_pairs_correct']==2 for v in totals(rs).values())
