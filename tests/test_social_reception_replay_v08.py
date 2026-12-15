import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_reception import head
from vibeweights.social_reception_replay import audit
from test_individual_reception_credit_v08 import Receiver,B

def test_full_receiver_replay_with_individual_credit_and_frozen_episode():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values
            return ok,float(ok)
        for ep,learn in [('p1',True),('p2',True),('h',False)]:
            p.run('s',ep,[1.],'New question?',oracle,oracle_id='fixture',all_active=True,
                learn=learn,text_budget={**B,'individual_reception_credit':1})
        r=audit(c.db,'s')
        assert r['episodes']==3 and r['native_calls']==18 and r['updates']==2
        for k in ('a','b'):
            w,rev,h=head(c.db,'s',k,134)
            assert r['final_heads'][k]==dict(weights=w.tolist(),revision=rev,sha256=h)
        assert not r['native_regeneration'] and len(trace)==18
        c.db.execute("UPDATE social_reception_heads_v1 SET weights='[]' WHERE owner='a' AND revision=1")
        c.db.commit()
        with pytest.raises(ContractError,match='exact replayed reception weight transition'):audit(c.db,'s')
    finally:c.close()
