import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_contextual_perception as m
def test_fixed_triples_and_assessment():
    rows=m.cohort()
    assert len(rows)==15
    assert all(set(r)=={'id','question'} for r in rows)
    # Synthetic geometry control, not a native result.
    receipts=[dict(id=r['id'],perception=dict(impulse=[1.,0.] if i%3!=2 else [0.,1.])) for i,r in enumerate(rows)]
    result=m.summarize(rows,receipts)
    assert result['contextual_preference_count']==5
    assert result['total']==5
    assert m.SOCIAL not in [r['question'] for r in rows]
