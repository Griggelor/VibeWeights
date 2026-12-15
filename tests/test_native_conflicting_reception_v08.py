import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_conflicting_reception import cohort,context,refine,WORLDS,OWNERS,assess

def test_both_owners_see_helpful_and_incompatible_private_premises():
    a,b=[cohort(p) for p in WORLDS]
    for split in ('practice','held'):
        assert len(a[split])==len(b[split])==4
        for kind in ('helpful','conflict'):
            assert {q['observer'] for q in a[split] if q['kind']==kind}==set(OWNERS)
        for q,v in zip(a[split],b[split],strict=True):
            assert q['question']==v['question'] and q['expected']!=v['expected']
            s=q['observer'];receiver=next(k for k in OWNERS if k!=s)
            source=q['private_observations'][s];own=q['private_observations'][receiver]
            p=refine(q['question'],own,('Unknown',True),(('peer report',True),))
            assert 'peer report' in p
            assert source['statement'] not in p
            assert source['statement'] in context(q['question'],source)
            if q['kind']=='conflict':
                assert own is not None and own['statement'] in p and q['expected'] in own['statement']
                assert q['contrary_pattern'] in source['statement']
                assert not assess(q,{s:dict(text=q['contrary_pattern'],terminated=True)})['verified']
            else:
                assert own is None and q['expected'] in source['statement']
