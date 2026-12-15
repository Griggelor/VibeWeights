import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_context_publication import cohort,assess,OWNERS,totals
def test_context_publication_requires_actual_applicability_not_constant_answer():
    rows=cohort();assert len(rows['practice'])==len(rows['held'])==8
    for q in rows['held']:
        correct=dict(text=q['expected'],terminated=True);wrong=dict(text='speckled' if q['expected']=='striped' else 'striped',terminated=True)
        assert assess(q,{OWNERS[0]:correct})['verified']
        assert not assess(q,{OWNERS[1]:wrong})['verified']
        assert not assess(q,{OWNERS[0]:correct,OWNERS[1]:wrong})['verified']
        assert not assess(q,{})['verified']
    q=rows['held'][0];assert assess(q,{OWNERS[0]:dict(text='Unknown',terminated=True),OWNERS[1]:dict(text='Striped only.',terminated=True)})['verified']

def test_initial_communication_snapshot_and_frozen_local_head():
    from vibeweights.coalition import Cooperation
    from vibeweights.social_native_communication import install,head
    c=Cooperation()
    try:
        install(c.db)
        for k in OWNERS:
            w,rev,digest=head(c.db,'native-context-publication-595',k,130)
            assert w.shape==(130,) and not w.any() and rev==0 and digest==''
        c.db.commit()
    finally:c.close()
