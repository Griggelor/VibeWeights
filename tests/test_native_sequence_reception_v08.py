import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_sequence import cohort,ARMS

def test_fresh_sequence_cohort_and_matched_counter_source():
    c=cohort()
    assert len(c['train'])==56 and len(c['held'])==28
    assert {q['prompt'] for q in c['train']}.isdisjoint(q['prompt'] for q in c['held'])
    for split,n in [('train',12),('held',6)]:
        for i in range(n):
            sub=[q for q in c[split] if q['pair']==i]
            assert len(sub)==4
            for q in sub:
                other=next(x for x in sub if x['rule']==q['rule'] and x['swap']!=q['swap'])
                assert other['options']==q['options'][::-1] and other['label']!=q['label']
                assert q['rule'] not in q['explicit']
    assert ARMS==('baseline','last','mean','attention','attention-counter-source')
