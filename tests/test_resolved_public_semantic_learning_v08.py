import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_joint_semantic_replay import audit_episode
from test_social_native_reception_v08 import Receiver,B
from test_social_semantic_feedback_v08 import feedback,OID

J={**B,'local_communication':1,'joint_social':1,'semantic_feedback':1,'individual_reception_credit':1}
G={**J,'resolved_public_semantic_learning':1}

def classified_feedback(values):
    result=feedback(values)
    for value,judgment in zip(values,result['judgments'],strict=True):
        if value=='neutral':
            judgment['claims']=[dict(proposition_id='explicit-abstention',claim=value,
                status='underdetermined',role='supporting',evidence_sha256=[])]
    return result

@pytest.mark.parametrize('classified',[False,True])
def test_joint_public_guard_blocks_all_updates_without_extra_native_calls(classified):
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        oracle=classified_feedback if classified else feedback
        rec=p.run('s','p',[1.],'Which result?',oracle,oracle_id=OID,all_active=True,text_budget=G)
        nt=rec['native_text'];res=nt['public_learning_resolution']
        assert res['response_count']==6 and rec['core_calls']==len(trace)==6
        assert res['all_public_responses_classified']==res['effective_learning']==classified
        assert res['requested_learning'] and res['withheld_owners']==[]
        assert bool(nt['reception']['updates'])==bool(nt['communication']['updates'])==bool(rec['updates'])==classified
        assert nt['reception']['evidence']['a']['target']==-1.
        audit_episode(rec)
        bad=copy.deepcopy(rec);bad['native_text']['public_learning_resolution']['effective_learning']=not classified
        with pytest.raises(ContractError,match='exact archived public semantic learning resolution'):audit_episode(bad)
        frozen=p.run('s','h',[1.],'Which result?',oracle,oracle_id=OID,
            all_active=True,text_budget=G,learn=False)
        assert not frozen['native_text']['public_learning_resolution']['effective_learning']
        assert not frozen['updates'] and not frozen['native_text']['communication']['updates']
        assert not frozen['native_text']['reception']['updates']
        audit_episode(frozen)
        with pytest.raises(ContractError,match='explicit native text budget'):
            p.run('s','bad',[1.],'Which result?',oracle,oracle_id=OID,all_active=True,
                text_budget={**G,'resolved_semantic_learning':1})
    finally:c.close()

def test_withheld_private_response_not_classified_or_passed_to_verifier():
    c=Cooperation();trace=[];seen=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        first=p.run('s','p',[1.],'Which result?',classified_feedback,oracle_id=OID,all_active=True,text_budget=J)
        assert 'public_learning_resolution' not in first['native_text']
        assert first['native_text']['communication']['evidence']['b']['target']==-1.
        def oracle(values):
            seen.append(values)
            assert 'misleading' not in values
            return classified_feedback(values)
        rec=p.run('s','next',[1.],'Which result?',oracle,oracle_id=OID,all_active=True,text_budget=G)
        nt=rec['native_text'];res=nt['public_learning_resolution']
        assert res['public_owners']==['a'] and res['withheld_owners']==['b']
        assert res['response_count']==2 and res['all_public_responses_classified'] and res['effective_learning']
        assert rec['core_calls']==3 and nt['exchange']['private_initial']['b']['text']=='misleading'
        assert nt['communication']['evidence']['b']['target'] is None
        before=len(seen);audit_episode(rec);assert len(seen)==before
    finally:c.close()
