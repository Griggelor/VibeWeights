import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.dialogue_learning import pin
from vibeweights.social_semantic_feedback import CONTRACT
from vibeweights.social_reception_replay import audit
from test_individual_reception_credit_v08 import Receiver,B
from test_social_semantic_feedback_v08 import V,OID

@pytest.mark.parametrize('classified',[False,True])
def test_unresolved_actual_response_does_not_change_any_heads(classified):
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values
            def claims(v):
                if v=='correct':
                    return [dict(proposition_id='p-correct',claim=v,status='supported',role='decisive',evidence_sha256=['b'*64])]
                return [dict(proposition_id='p-abstention',claim=v,status='underdetermined',
                    role='supporting' if classified else 'unresolved',evidence_sha256=[])]
            return dict(contract=CONTRACT,verifier_sha256=V,verified=ok,utility=float(ok),
                group_rationale='Constructed independent assessment.',
                judgments=[dict(response_sha256=pin(v),claims=claims(v)) for v in values])
        budget={**B,'individual_reception_credit':1,'semantic_feedback':1,'resolved_semantic_learning':1}
        rec=p.run('s','p',[1.],'New question?',oracle,oracle_id=OID,
            all_active=True,text_budget=budget,learn=True)
        res=rec['native_text']['learning_resolution']
        assert res['all_responses_classified']==res['effective_learning']==classified
        assert res['requested_learning'] and res['response_count']==6
        assert rec['core_calls']==6 and len(trace)==6
        assert bool(rec['updates'])==classified
        assert bool(rec['native_text']['reception']['updates'])==classified
        assert audit(c.db,'s')['updates']==int(classified)
        if not classified:
            assert res['unresolved'] and rec['native_text']['reception']['evidence']['a']['target']==1.
        frozen=p.run('s','h',[1.],'New question?',oracle,oracle_id=OID,
            all_active=True,text_budget=budget,learn=False)
        assert not frozen['native_text']['learning_resolution']['effective_learning']
        assert not frozen['updates'] and not frozen['native_text']['reception']['updates']
        assert audit(c.db,'s')['updates']==int(classified)
        with pytest.raises(ContractError,match='explicit native text budget'):
            p.run('s','bad',[1.],'New question?',oracle,oracle_id=OID,all_active=True,
                text_budget={**budget,'local_communication':1,'joint_social':1})
    finally:c.close()
