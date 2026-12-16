import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.social_native_text import normalize_budget
from vibeweights.social_native_joint import publication_shot
from cohort_joint_publication_fit_control import cohort,ARMS,WORLDS,OWNERS,BUDGETS
from cohort_joint_conflict_control import cohort as previous
from probe_native_joint_publication_fit_control import run_study,cold,session
from test_matched_membership_control_v08 import FixtureObserver

def fixture_cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v]
    return [FixtureObserver(k,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]

def test_neutral_histories_matched_publication_fit_and_cold(tmp_path):
    p=WORLDS[0];tasks=cohort(p)
    assert not {q['question'] for rows in tasks.values() for q in rows}&{q['question'] for rows in previous(p).values() for q in rows}
    assert session(p,'sgd')==session(p,'stratified')
    assert all(normalize_budget(BUDGETS[k])==BUDGETS[k] for k in ARMS)
    assert {k:v for k,v in BUDGETS['stratified'].items() if k!='joint_stratified_publication'}==BUDGETS['sgd']
    out=tmp_path/'study';r=run_study(p,out,{'fixture':True},fixture_cores)
    assert r['arms']['sgd']['initial_heads']==r['arms']['stratified']['initial_heads']
    for arm in ARMS:
        v=r['arms'][arm];assert v['replay']['episodes']==8
        assert all(not x['receipt']['updates'] and not x['receipt']['native_text']['communication']['updates'] for x in v['held'])
        assert all(('fit' in u)==(arm=='stratified') for x in v['practice'] for u in x['receipt']['native_text']['communication']['updates'])
    cold(p,out,fixture_cores)
    assert (out/'cold.json').is_file()
