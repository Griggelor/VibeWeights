import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.social_reception_replay import check_score,audit
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from test_individual_reception_credit_v08 import Receiver,B

def test_portable_dot_bound_and_exact_material():
    f=torch.tensor([.6,.8]);w=.35*f
    v=float(w@f)
    assert check_score(v,w,f)==0.
    assert check_score(v+2.**-25,w,f)>0.
    with pytest.raises(ContractError,match='outside FP32 bound'):check_score(v+.01,w,f)
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values
            return ok,float(ok)
        for ep,learn in [('p',True),('h',False)]:
            p.run('s',ep,[1.],'New question?',oracle,oracle_id='fixture',all_active=True,
                learn=learn,text_budget={**B,'individual_reception_credit':1})
        original=audit(c.db,'s');portable=audit(c.db,'s',portable_scores=True)
        assert portable['exact_feature_and_weight_replay'] and portable['decision_signs_preserved']
        assert portable['final_heads']==original['final_heads']
        c.db.execute("UPDATE social_reception_heads_v1 SET weights='[]' WHERE owner='a' AND revision=1")
        c.db.commit()
        with pytest.raises(ContractError,match='exact replayed reception weight transition'):
            audit(c.db,'s',portable_scores=True)
    finally:c.close()
