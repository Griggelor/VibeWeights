import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_communication import head,feature
from vibeweights.social_selection import evaluate_selection
from test_social_native_text_v08 import Peer,B,oracle

def test_local_communication_private_thought_and_published_evidence():
    c=Cooperation()
    try:
        p,q=Peer('a','correct'),Peer('b','false')
        z=SocialPopulation(c,[p,q],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        budget={**B,'causal_social_credit':1,'local_communication':1}
        def run(e,learn=True):
            def assess(values):
                assert len(p.calls)==len(q.calls)  # all private proposals before verifier
                return oracle(values)
            return z.run('s',e,[1.],'New question?',assess,oracle_id='fixture',all_active=True,learn=learn,text_budget=budget)
        r=run('first')
        assert not r['verified'] and r['native_text']['communication']['published']==['a','b']
        assert r['native_text']['communication']['evidence']['b']['credit']['target']==-1.
        old=z._head('s','b','')[1:]
        r=run('second')
        comm=r['native_text']['communication']
        assert r['members']==['a','b'] and comm['published']==['a'] and comm['withheld']==['b']
        assert r['verified'] and r['candidate']==['correct'] and r['released'] is None
        assert r['contributions']['b']['text']=='false' and r['core_calls']==2
        assert comm['all_proposals_assessment']['verified'] is False
        assert comm['evidence']['b']['credit']['target']==-1.
        assert z._head('s','b','')[1:]==old
        assert not any(u['owner']=='b' for u in r['updates'])
        h=head(c.db,'s','b',len(feature([1.],r['contributions']['b'])))[1:]
        frozen=run('held',False)
        assert frozen['verified'] and not frozen['updates'] and not frozen['native_text']['communication']['updates']
        assert head(c.db,'s','b',67)[1:]==h
        assert run('held',False)['historical'] and len(p.calls)==len(q.calls)==3
        with pytest.raises(ContractError):evaluate_selection(z,'s','b',[],dependencies_clear=False,proposal_policy='additive-v1',text_budget=budget)
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE owner='b' AND revision=2")
        c.db.commit()
        with pytest.raises(ContractError,match='communication head integrity'):run('tampered')
    finally:c.close()

def test_incompatible_exchange_is_refused_before_private_generation():
    c=Cooperation()
    try:
        p=Peer('a','correct')
        z=SocialPopulation(c,[p],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        with pytest.raises(ContractError):
            z.run('s','e',[1.],'Question?',oracle,oracle_id='fixture',all_active=True,
                  text_budget={**B,'max_members':2,'exchange_rounds':1,'causal_social_credit':1,'local_communication':1})
        assert not p.calls
    finally:c.close()
