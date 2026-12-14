import json
import sys
import zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_generated_world_models as m
import review_native_generated_world_models as v
from vibeweights.dialogue_learning import pin
from probe_conversational_fact_offspring import canonical

def fixture(tmp):
    db=tmp/'source.sqlite'
    def infer(row):
        text={'proposal-one':'The device heats matte capsules only.',
              'proposal-two':'The device heats nearby capsules only.'}.get(row['id'],'Synthetic fixture response.')
        return dict(id=row['id'],text=text,terminated=True)
    e=m.exercise(db,infer);co=m.cohort()
    r=dict(contract='dev496-native-generated-world-models-v1',status='COMPLETED',source_unchanged=True,
           admission=False,semantic_disposition='UNREVIEWED',experiment=e,
           cohort_sha256=v.sha(canonical(co)),journal_sha256=v.sha(db.read_bytes()))
    original={'report.json':canonical(r),'cohort.json':canonical(co),'journal.sqlite':db.read_bytes()}
    def receipt(raw,verdict):return dict(native_sha256=pin(raw),verdict=verdict,rationale='Synthetic host annotation.')
    review=dict(contract=v.CONTRACT,reviewer='fixture-reviewer',report_sha256=v.sha(original['report.json']),
                journal_sha256=v.sha(original['journal.sqlite']),
                proposals=[dict(candidate=p['candidate'],record=p['record'],**receipt(p['native'],'adequate')) for p in e['proposals']],
                distinctness=dict(proposal_sha256=[pin(p['native']) for p in e['proposals']],verdict='distinct',rationale='Fixture.'),
                design=receipt(e['design'],'adequate'),
                predictions=[dict(prediction=p['record'],native_sha256=pin(p['native']),entailment='correct',
                           observation='consistent' if p['candidate']=='one' else 'contradicted',
                           rationale='Synthetic judgment only.') for p in e['predictions']],
                unknown_controls=[dict(candidate=p['candidate'],**receipt(p['native'],'correct')) for p in e['unknown_controls']])
    return original,review,db
def test_complete_review_and_cold_revision(tmp_path):
    original,review,db=fixture(tmp_path)
    archive=tmp_path/'original.zip'
    with zipfile.ZipFile(archive,'w') as z:
        for n,b in original.items():z.writestr(n,b)
    review_path=tmp_path/'review.json';review_path.write_text(json.dumps(review),encoding='utf-8')
    output=tmp_path/'reviewed';v.main(archive,v.sha(archive.read_bytes()),review_path,output)
    result=json.loads((output/'review-report.json').read_text(encoding='utf-8'))
    assert result['proposal_pair_eligible']
    assert result['selection']['comparison_status']=='REVISED_HYPOTHESIS'
    assert result['selection']['rule']=='The device heats matte capsules only.'
    assert result['cold']['current_model']==result['selection']['current_model']
    assert not result['admission'] and not result['independent_empirical_verification']
    assert db.read_bytes()==original['journal.sqlite']
@pytest.mark.parametrize('bad',('inadequate','equivalent','incorrect'))
def test_inadequate_duplicate_or_lucky_not_qualified(tmp_path,bad):
    original,review,_=fixture(tmp_path)
    if bad=='inadequate':review['proposals'][0]['verdict']='inadequate'
    elif bad=='equivalent':review['distinctness']['verdict']='equivalent'
    else:review['predictions'][0]['entailment']='incorrect'
    result=v.apply(original,review,tmp_path/'reviewed.sqlite')
    assert result['selection']['comparison_status']=='UNRESOLVED'
    assert result['cold']['model_status']=='CONFLICTED'
def test_incomplete_review_refused(tmp_path):
    original,review,_=fixture(tmp_path)
    review['unknown_controls'].pop()
    with pytest.raises(RuntimeError):v.apply(original,review,tmp_path/'bad.sqlite')
    assert not (tmp_path/'bad.sqlite').exists()
