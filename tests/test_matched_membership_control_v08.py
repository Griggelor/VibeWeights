import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.dialogue_learning import pin
from test_social_native_exchange_v08 import Peer
from cohort_matched_membership_control import cohort,WORLDS,OWNERS,requests,ARMS
from cohort_joint_conflict_control import cohort as prior
from probe_native_matched_membership_control import run_study,cold_study

class FixtureObserver(Peer):
    def __init__(self,id,records):
        super().__init__(id,[]);self.records=records;self.records_sha=pin(records);self.calls=0
    def answer(self,q):
        obs=self.records[q]
        return obs['statement'].split(' affects ')[1].split()[0] if obs else 'Unknown'
    def propose_text(self,q,limit):
        self.calls+=1;return self.response(self.answer(q),q)
    def refine_text(self,q,own,peers,limit):
        self.calls+=1
        value=self.answer(q)
        if value=='Unknown' and peers:value=peers[0][0]
        return self.response(value,[q,own,peers])

def fixture_cores(source,pattern):
    rows=[q for v in cohort(pattern).values() for q in v]
    return [FixtureObserver(k,{q['question']:q['private_observations'][k] for q in rows}) for k in OWNERS]

def test_exact_common_practice_and_frozen_held_intervention(tmp_path):
    p=WORLDS[0];tasks=cohort(p);schedule=requests(tasks)
    assert not {q['question'] for rows in tasks.values() for q in rows}&{q['question'] for rows in prior(p).values() for q in rows}
    assert [schedule[q['id']]['shots'] for q in tasks['practice']]==[2]*4
    assert [schedule[q['id']]['shots'] for q in tasks['held']]==[0]*4
    output=tmp_path/'study'
    r=run_study(p,output,{'fixture':True},fixture_cores)
    assert set(r['branch_initial_sha256'].values())=={r['practice_sha256']}
    assert r['native_calls']==r['practice_replay']['native_calls']+sum(v['native_held_calls'] for v in r['arms'].values())
    for arm in ARMS:
        v=r['arms'][arm]
        assert v['replay']['episodes']==8 and v['totals']['membership_shots']==0
        assert all(not x['receipt']['updates'] for x in v['held'])
    assert all(x['receipt']['members']==sorted(OWNERS) for x in r['arms']['forced-held']['held'])
    assert cold_study(p,output,fixture_cores)['cold_exact']
