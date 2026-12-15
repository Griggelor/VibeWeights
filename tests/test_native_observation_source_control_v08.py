import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_observation_source_control import cohort,assess,totals,WORLDS,FORMATS
def test_same_question_opposite_explicit_observations_and_scope():
    rows=cohort()
    assert len(rows)==8
    for w in WORLDS:
        a={r['arm']:r for r in rows if r['world']==w}
        assert len({r['question'] for r in a.values()})==1
        assert a['ribbed']['expected']=='ribbed' and a['dotted']['expected']=='dotted'
        assert a['other-ribbed']['expected']==a['absent']['expected']=='unknown'
        assert a['other-ribbed']['observation']['scope']!=w
        assert assess(a['ribbed'],dict(text='Ribbed surface marking.',terminated=True))['verified']
        assert not assess(a['other-ribbed'],dict(text='Ribbed surface marking.',terminated=True))['verified']
    out=[dict(world=q['world'],arm=q['arm'],formats={f:dict(assessment=assess(q,dict(text=q['expected'],terminated=True))) for f in FORMATS}) for q in rows]
    assert all(v==dict(confirmed=4,opposing_pairs=2,absent=2,wrong_scope=2) for v in totals(out).values())
