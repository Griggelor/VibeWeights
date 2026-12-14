import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_actual_world_experience_transfer as m
def test_new_transfer_prompts_no_history_or_targets():
    co=dict(current=dict(rule='Current rule.',conditions='Conditions.'),
            initial=dict(rule='Historical rule.',conditions='Conditions.'),
            rounds=[dict(scenario='Previously tested question.',observation='Historical observation.')])
    rows=m.rows(co)
    assert len(rows)==12
    for i,r in enumerate(rows):
        if i%3==0:assert r['context']==[]
        if i%3==1:assert 'Historical rule.' in str(r['context'])
        if i%3==2:assert 'Current rule.' in str(r['context']) and 'Historical rule.' not in str(r['context'])
        assert 'Historical observation.' not in str(r) and 'Previously tested question.' not in str(r)
        assert 'criterion' not in r
