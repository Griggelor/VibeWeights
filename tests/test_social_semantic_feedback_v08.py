import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_semantic_feedback import CONTRACT
from vibeweights.dialogue_learning import pin
from test_social_native_reception_v08 import Receiver,B

V='a'*64
OID='semantic-'+V
SB={**B,'semantic_feedback':1}

def feedback(values):
    ok='correct' in values and not any(v in ('false','misleading') for v in values)
    return dict(contract=CONTRACT,verifier_sha256=V,verified=ok,
        utility=1. if ok else -1. if 'false' in values else 0.,
        group_rationale='Synthetic independent reference assessment.',
        judgments=[dict(response_sha256=pin(v),claims=[] if v=='neutral' else [
            dict(proposition_id='p-correct' if v=='correct' else 'p-false',
                 claim=v,status='supported' if v=='correct' else 'contradicted',
                 role='decisive',evidence_sha256=['b'*64])]) for v in values])

def test_semantic_feedback_is_bound_deduplicated_and_after_native_calls():
    c=Cooperation();trace=[];seen=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            assert len(trace)==6
            assert values not in seen
            seen.append(values);return feedback(values)
        r=p.run('s','e',[1.],'Which result?',oracle,oracle_id=OID,all_active=True,text_budget=SB)
        f=r['native_text']['semantic_feedback']
        assert len(seen)==f['actual_verifier_calls']==r['oracle_calls']
        assert len(f['annotations'])==len(seen)
        assert f['opportunities']['b']['peer_initial_decisive']==['p-correct']
        assert f['opportunities']['b']['still_absent_with_peer']==['p-correct']
        assert not f['opportunities']['b']['causal_reward_inferred']
        assert r['native_text']['reception']['evidence']['a']['target']==-1.
        assert r['native_text']['reception']['evidence']['b']['target'] is None
        assert p.run('s','e',[1.],'Which result?',oracle,oracle_id=OID,all_active=True,text_budget=SB)['historical']
        assert len(trace)==6
    finally:c.close()

def test_bad_semantic_evidence_rolls_back_all_learning():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def invalid(values):
            r=feedback(values)
            if r['judgments']:r['judgments'][0]['response_sha256']='0'*64
            return r
        with pytest.raises(ContractError,match='exact response binding'):
            p.run('s','e',[1.],'Which result?',invalid,oracle_id=OID,all_active=True,text_budget=SB)
        assert not c.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session='s'").fetchone()
        assert p._head('s','a','')[1]==0
    finally:c.close()
