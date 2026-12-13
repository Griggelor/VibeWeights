import json
import sys
import zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_native_world_model_competition as m
import review_native_world_competition as v
from vibeweights.dialogue_learning import pin
from probe_conversational_fact_offspring import canonical

def fixture(tmp):
    db=tmp/'source.sqlite'
    def infer(row):
        return dict(id=row['id'],text='Synthetic fixture prediction, not model evidence.',terminated=True)
    exp=m.exercise(db,infer)
    co=m.cohort()
    report=dict(contract='dev492-native-world-model-competition-v1',status='COMPLETED',source_unchanged=True,
                admission=False,semantic_disposition='UNREVIEWED',experiment=exp,
                cohort_sha256=v.sha(canonical(co)),journal_sha256=v.sha(db.read_bytes()))
    original={'report.json':canonical(report),'cohort.json':canonical(co),'journal.sqlite':db.read_bytes()}
    review=dict(contract=v.CONTRACT,reviewer='fixture-reviewer',report_sha256=v.sha(original['report.json']),
                journal_sha256=v.sha(original['journal.sqlite']),
                rows=[dict(prediction=p['record'],native_sha256=pin(p['native']),entailment='correct',
                           observation='consistent' if p['candidate']=='marker' else 'contradicted',
                           rationale='Synthetic judgment for contract test only.') for p in exp['predictions']],
                alternative=dict(native_sha256=pin(exp['native_alternative']),verdict='uncertain',
                                 rationale='Synthetic fixture only.'))
    return original,review,db
def test_exact_review_and_cold_revision(tmp_path):
    original,review,db=fixture(tmp_path)
    archive=tmp_path/'source.zip'
    with zipfile.ZipFile(archive,'w') as z:
        for n,b in original.items():z.writestr(n,b)
    review_path=tmp_path/'review.json';review_path.write_text(json.dumps(review))
    output=tmp_path/'reviewed';v.main(archive,v.sha(archive.read_bytes()),review_path,output)
    result=json.loads((output/'review-report.json').read_text())
    assert result['selection']['comparison_status']=='REVISED_HYPOTHESIS'
    assert result['selection']['rule']==m.HYPOTHESES['marker']
    assert result['cold']['current_model']==result['selection']['current_model']
    assert result['admission'] is False
    assert not result['independent_empirical_verification']
    assert db.read_bytes()==original['journal.sqlite']
    with pytest.raises(RuntimeError):v.main(archive,'a'*64,review_path,tmp_path/'wrong')
def test_lucky_answer_cannot_support_model(tmp_path):
    original,review,db=fixture(tmp_path)
    review['rows'][0]['entailment']='incorrect'
    result=v.apply(original,review,tmp_path/'reviewed.sqlite')
    assert result['assessments'][0]['verdicts'][0]['verdict']=='inconclusive'
    assert result['selection']['comparison_status']=='UNRESOLVED'
    assert result['cold']['model_status']=='CONFLICTED'
def test_incomplete_or_modified_review_rejected(tmp_path):
    original,review,db=fixture(tmp_path)
    review['rows'][0]['native_sha256']='a'*64
    with pytest.raises(RuntimeError):v.apply(original,review,tmp_path/'bad.sqlite')
    assert not (tmp_path/'bad.sqlite').exists()
    review['rows'].pop()
    with pytest.raises(RuntimeError):v.validate(original,review)
