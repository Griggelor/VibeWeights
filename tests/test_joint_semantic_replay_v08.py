import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_joint_semantic_replay import audit_episode
from test_social_native_reception_v08 import Receiver,B
from test_social_semantic_feedback_v08 import feedback,OID

@pytest.mark.parametrize('individual',[False,True])
def test_joint_semantic_chronology_public_only(individual):
    c=Cooperation();trace=[];seen=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            seen.append(values);return feedback(values)
        budget={**B,'local_communication':1,'joint_social':1,'semantic_feedback':1}
        if individual:budget['individual_reception_credit']=1
        def run(ep,learn=True):
            return p.run('s',ep,[1.],'Which result?',oracle,oracle_id=OID,
                all_active=True,text_budget=budget,learn=learn)
        first=run('first');n=len(seen);t=len(trace)
        review=audit_episode(first)
        assert review['public_owners']==['a','b'] and review['annotations']==first['oracle_calls']
        assert len(seen)==n and len(trace)==t
        bad=copy.deepcopy(first);bad['native_text']['communication']['evidence']['b']['target']=.42
        with pytest.raises(ContractError,match='joint publication causal evidence'):audit_episode(bad)
        bad=copy.deepcopy(first);bad['native_text']['semantic_feedback']['evaluations'].reverse()
        with pytest.raises(ContractError,match='joint structured annotation chronology'):audit_episode(bad)
        second=run('second');review=audit_episode(second)
        assert review['public_owners']==['a'] and review['withheld_owners']==['b']
        assert second['core_calls']==3 and review['opportunities']=={}
        bad=copy.deepcopy(second);bad['native_text']['exchange']['private_initial']['b']['text']='not the stored response'
        with pytest.raises(ContractError,match='joint private/public proposal binding|withheld receipt preservation'):audit_episode(bad)
        # JSON roundtrip breaks Python shared-object aliases in the live receipt.
        import json
        detached=json.loads(json.dumps(second));detached['native_text']['exchange']['private_initial']['b']['text']='altered independently'
        with pytest.raises(ContractError,match='withheld receipt preservation'):audit_episode(detached)
        frozen=run('held',False)
        assert not frozen['updates'] and not frozen['native_text']['communication']['updates']
        assert not frozen['native_text']['reception']['updates']
        assert audit_episode(frozen)['native_regeneration'] is False
    finally:c.close()
