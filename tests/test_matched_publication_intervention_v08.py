import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from test_matched_membership_control_v08 import FixtureObserver
from cohort_matched_publication_intervention import cohort,WORLDS,OWNERS,ARMS,consent_scope
from cohort_joint_conflict_control import cohort as prior
from probe_native_matched_publication_intervention import run_study,cold_study

class ConsentedFixture(FixtureObserver):
    def __init__(self,id,records,scope):
        super().__init__(id,records);self.scope=scope
    def authorize_diagnostic_publication(self,question):
        return question in self.scope

def fixture_cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v]
    return [ConsentedFixture(k,{q['question']:q['private_observations'][k] for q in rows},consent_scope(pattern)) for k in OWNERS]

def test_exact_common_practice_publication_only_intervention(tmp_path):
    p=WORLDS[0];tasks=cohort(p)
    assert not {q['question'] for rows in tasks.values() for q in rows}&{q['question'] for rows in prior(p).values() for q in rows}
    output=tmp_path/'study';r=run_study(p,output,{'fixture':True},fixture_cores)
    assert set(r['branch_initial_sha256'].values())=={r['practice_sha256']}
    assert r['native_calls']==r['practice_replay']['native_calls']+sum(v['native_held_calls'] for v in r['arms'].values())
    assert len(r['paired_held'])==4 and all(x['same_initial_proposal_pins'] for x in r['paired_held'])
    for arm in ARMS:
        assert r['arms'][arm]['replay']['episodes']==8
        assert all(not x['receipt']['updates'] for x in r['arms'][arm]['held'])
    assert all(x['control_public']==sorted(OWNERS) for x in r['paired_held'])
    assert cold_study(p,output,fixture_cores)['cold_exact']
