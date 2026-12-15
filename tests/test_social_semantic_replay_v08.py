import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.dialogue_learning import pin
from vibeweights.social_semantic_feedback import CONTRACT
from vibeweights.social_semantic_replay import audit_episode
from vibeweights.social_reception_replay import audit
from test_individual_reception_credit_v08 import Receiver,B
from test_social_semantic_feedback_v08 import V,OID

@pytest.mark.parametrize('individual',[False,True])
def test_structured_annotations_replayed_without_live_oracle(individual):
    c=Cooperation();trace=[];calls=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            calls.append(values);ok='correct' in values
            return dict(contract=CONTRACT,verifier_sha256=V,verified=ok,utility=float(ok),
                group_rationale='Constructed independent assessment.',
                judgments=[dict(response_sha256=pin(v),claims=[dict(proposition_id='p-correct',
                    claim=v,status='supported',role='decisive',evidence_sha256=['b'*64])]
                    if v=='correct' else []) for v in values])
        budget={**B,'semantic_feedback':1}
        if individual:budget['individual_reception_credit']=1
        for ep,learn in [('p',True),('h',False)]:
            rec=p.run('s',ep,[1.],'New question?',oracle,oracle_id=OID,
                all_active=True,text_budget=budget,learn=learn)
        n=len(calls)
        assert audit_episode(rec)['annotations']==rec['oracle_calls']
        replay=audit(c.db,'s')
        assert replay['native_calls']==12 and replay['updates']==int(individual)
        assert len(calls)==n and len(trace)==12
        bad=copy.deepcopy(rec);bad['native_text']['semantic_feedback']['opportunities']['a']['causal_reward_inferred']=True
        with pytest.raises(ContractError,match='exact structured annotation evaluation chronology'):audit_episode(bad)
        bad=copy.deepcopy(rec);bad['native_text']['semantic_feedback']['annotations'][0]['feedback']['utility']=.42
        with pytest.raises(ContractError,match='exact archived annotation digest'):audit_episode(bad)
    finally:c.close()
