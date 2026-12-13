import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_persistent_world_revision as m
from vibeweights.application import Application

def test_persistent_reference_revision_and_native_receipts(tmp_path):
    path=tmp_path/'journal.sqlite'
    prompts=[]
    def infer(row):
        prompts.append(row)
        # Scripted fixture, no native language competence claim.
        return dict(id=row['id'],text='An unverified alternative explanation or expectation.',terminated=True)
    result=m.exercise(path,infer)
    assert len(prompts)==13 and len(result['native_rows'])==12
    assert result['cold_revision_exact']
    assert result['records']['native_candidate']!=result['records']['reference_candidate']
    assert result['records']['revised']!=result['records']['conflict']
    for row in prompts:
        if row['id'].startswith('empty-'):assert not row['context']
        if row['id'].startswith('before-'):assert m.INITIAL in row['context'][0]['content']
        if row['id'].startswith('after-'):
            assert m.ALTERNATIVE in row['context'][0]['content']
            assert m.INITIAL not in str(row['context'])
        assert 'criterion' not in row
    with Application(m.ROOT,journal_path=path,dialogue_owner=m.OWNER) as app:
        current=m.call(app,'read')
        assert current['current_model']==result['records']['revised']
        assert current['rule']==m.ALTERNATIVE
        assert not current['empirically_verified']
