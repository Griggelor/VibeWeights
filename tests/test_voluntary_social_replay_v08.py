"""Fixture-only natural membership and actual preceding local learning."""
import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_head_replay import STRATIFIED_POLICY
from vibeweights.social_all_active_replay import audit
from test_social_native_exchange_v08 import Peer
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID

class Complement(Peer):
    def answer(self,q):
        return 'correct' if self.id=='a' else 'complement' if q=='Pair?' else 'neutral'
    def propose_text(self,q,limit):
        self.trace.append(('initial',self.id,q))
        return self.response(self.answer(q),q)
    def refine_text(self,q,own,peers,limit):
        self.trace.append(('refine',self.id,q))
        return self.response(self.answer(q),[q,own,peers])

def pair_feedback(values):
    result=classified_feedback(values)
    result['verified']='correct' in values and 'complement' in values
    result['utility']=1. if result['verified'] else 0.
    for value,judgment in zip(values,result['judgments'],strict=True):
        if value=='complement':
            judgment['claims'][0].update(proposition_id='p-complement',status='supported')
    return result

def test_voluntary_membership_from_actual_prior_updates_and_frozen_held():
    c=Cooperation();trace=[];requests={}
    try:
        p=SocialPopulation(c,[Complement('a',trace),Complement('b',trace)],width=2,
            credit_policy=POLICY,head_policy=STRATIFIED_POLICY,impulse_source_sha256='a'*64)
        def run(ep,x,q,shots=0,learn=True,oracle=classified_feedback):
            requests[ep]=dict(shots=shots,seed=3)
            return p.run('s',ep,x,q,oracle,oracle_id=OID,learn=learn,
                shots=shots,seed=3,all_active=False,text_budget=G)
        empty=run('empty',[1.,0.],'Empty?')
        assert empty['members']==[] and empty['core_calls']==0 and not empty['updates']
        pair=run('p1',[1.,0.],'Pair?',2,oracle=pair_feedback)
        assert not pair['self_activated'] and sorted(pair['shot_ids'])==['a','b']
        assert pair['native_text']['social_maturation']['invitations']['a']['b']==1.
        second=run('p2',[0.,1.],'Solo?',2)
        assert second['members']==['a','b']
        held=run('h',[.3,.9],'Held?',learn=False)
        assert held['self_activated']==['a'] and held['members']==['a','b']
        assert any(e['kind']=='INVITE' and e['owner']=='a' and e['peer']=='b' for e in held['events'])
        assert not held['shot_ids'] and not held['updates']
        n=len(trace);result=audit(c.db,'s',membership_requests=requests)
        assert result['contract']=='native-voluntary-social-four-head-replay-v1'
        assert result['membership_chronology'][-1]['accepted_invitations']==1 and len(trace)==n
        wrong={**requests,'h':dict(shots=0,seed=4)}
        with pytest.raises(ContractError,match='exact explicit native social episode request'):
            audit(c.db,'s',membership_requests=wrong)
        c.db.execute('SAVEPOINT corrupt')
        row=c.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session='s' AND episode='h'").fetchone()
        rec=json.loads(row[0]);rec['events']=[e for e in rec['events'] if e['kind']!='INVITE']
        c.db.execute("UPDATE social_episodes_v1 SET receipt=?,receipt_sha=? WHERE session='s' AND episode='h'",
            (json.dumps(rec),_hash(rec)))
        with pytest.raises(ContractError,match='exact voluntary membership event chronology'):
            audit(c.db,'s',membership_requests=requests)
        c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s',membership_requests=requests)==result
    finally:c.close()
