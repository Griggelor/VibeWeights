import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.dialogue_learning import pin
from vibeweights.social_semantic_feedback import CONTRACT
from test_individual_reception_credit_v08 import Receiver,B
from test_social_semantic_feedback_v08 import V,OID

def test_semantic_individual_intervention_deduplicated_and_bound_to_real_responses():
    c=Cooperation();trace=[];seen=set()
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            assert len(trace)==6 and values not in seen
            seen.add(values);ok='correct' in values
            return dict(contract=CONTRACT,verifier_sha256=V,verified=ok,utility=float(ok),
                group_rationale='Constructed independent assessment.',
                judgments=[dict(response_sha256=pin(v),claims=[dict(proposition_id='p-correct',
                    claim=v,status='supported',role='decisive',evidence_sha256=['b'*64])]
                    if v=='correct' else []) for v in values])
        budget={**B,'individual_reception_credit':1,'semantic_feedback':1}
        with pytest.raises(ContractError,match='exact verifier identifier'):
            p.run('s','bad',[1.],'New question?',oracle,oracle_id='invalid',
                all_active=True,text_budget=budget)
        assert not trace and not seen
        r=p.run('s','e',[1.],'New question?',oracle,oracle_id=OID,
            all_active=True,text_budget=budget)
        nt=r['native_text'];s=nt['semantic_feedback'];a=nt['reception']['evidence']['a']
        assert r['verified'] and r['core_calls']==6 and r['oracle_calls']==len(seen)
        assert s['actual_verifier_calls']==len(s['annotations'])==len(seen)
        assert a['group_target'] is None and a['individual_target']==a['target']==1.
        assert s['opportunities']['a']['appears_only_in_peer_conditioned']==['p-correct']
        assert not s['opportunities']['a']['causal_reward_inferred']
        assert s['reception_credit_contract']==nt['reception']['credit_contract']
        assert not s['learning_uses_existing_causal_target_only'] and not s['proposition_annotation_reward']
        assert s['learning_uses_verified_group_or_individual_intervention']
        assert len(nt['reception']['updates'])==1
        assert p.run('s','e',[1.],'New question?',oracle,oracle_id=OID,
            all_active=True,text_budget=budget)['historical']
        assert len(trace)==6
    finally:c.close()
