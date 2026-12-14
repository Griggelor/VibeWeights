import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_generated_world_models as m
from vibeweights.application import Application

def test_native_prose_not_replaced_and_prospective_order(tmp_path):
    path=tmp_path/'journal.sqlite'
    calls=[]
    def infer(row):
        calls.append(row)
        # Deliberately different fixture hypotheses; no native success claim.
        text={'proposal-one':'The device heats matte capsules only.',
              'proposal-two':'The device heats nearby capsules only.'}.get(row['id'],'Fixture response.')
        return dict(id=row['id'],text=text,terminated=True)
    r=m.exercise(path,infer)
    assert len(calls)==9 and len(r['predictions'])==4
    assert [x['rule'] for x in r['proposals']]==['The device heats matte capsules only.','The device heats nearby capsules only.']
    assert all(x['record']<min(c['observation_record'] for c in r['contests']) for x in r['predictions'])
    assert r['unreviewed_selection']['comparison_status']=='UNRESOLVED'
    assert r['cold_current']['model_status']=='CONFLICTED'
    assert r['host_replacement_used'] is False
    for row in calls:
        for t in m.TESTS:
            assert t['observation'] not in str(row)
    for pred in r['predictions']:
        row=next(x for x in calls if x['id']==pred['native']['id'])
        rule=next(x['rule'] for x in r['proposals'] if x['candidate']==pred['candidate'])
        assert rule in row['context'][0]['content']
    with Application(m.ROOT,journal_path=path,dialogue_owner=m.OWNER) as a:
        assert m.act(a,'read')['current_model']==r['records']['conflict']
