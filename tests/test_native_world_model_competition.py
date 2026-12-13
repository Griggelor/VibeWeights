import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_world_model_competition as m
from vibeweights.application import Application
def test_actual_predictions_frozen_before_observations(tmp_path):
    path=tmp_path/'journal.sqlite';prompts=[]
    def infer(row):
        prompts.append(row)
        return dict(id=row['id'],text='A freely proposed expectation.',terminated=True)
    result=m.exercise(path,infer)
    assert len(prompts)==5 and len(result['predictions'])==4
    assert max(x['record'] for x in result['predictions'])<min(c['observation_record'] for c in result['contests'])
    assert max(x['record'] for x in result['contests'])<min(c['observation_record'] for c in result['contests'])
    for row in prompts:
        assert all(t['observation'] not in str(row) for t in m.TESTS)
        assert 'criteria' not in row
    assert result['unreviewed_selection']['comparison_status']=='UNRESOLVED'
    with Application(m.ROOT,journal_path=path,dialogue_owner=m.OWNER) as a:
        assert m.act(a,'read')['model_status']=='CONFLICTED'
        assert m.act(a,'read')['current_model']==result['records']['conflict']
