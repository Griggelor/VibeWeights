import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_communication import head
from vibeweights.social_publication_replay import audit
from test_social_native_text_v08 import Peer,B,oracle

def test_chronological_publication_replay_and_intermediate_tamper():
    c=Cooperation()
    try:
        p,q=Peer('a','correct'),Peer('b','false')
        pop=SocialPopulation(c,[p,q],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        budget={**B,'causal_social_credit':1,'local_communication':1}
        for ep,learn in [('p1',True),('p2',True),('p3',True),('h1',False)]:
            pop.run('s',ep,[1.],'New question?',oracle,oracle_id='fixture',all_active=True,learn=learn,text_budget=budget)
        r=audit(c.db,'s')
        assert r['episodes']==4 and r['native_calls']==8 and r['updates']==6
        for k in ('a','b'):
            w,rev,h=head(c.db,'s',k,67)
            assert r['final_heads'][k]==dict(weights=w.tolist(),revision=rev,sha256=h)
        assert not r['native_regeneration'] and len(p.calls)==len(q.calls)==4
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE owner='b' AND revision=1")
        c.db.commit()
        # The latest live head check alone need not detect older weight bytes.
        assert head(c.db,'s','b',67)[1]==3
        with pytest.raises(ContractError,match='exact replayed publication weight transition'):
            audit(c.db,'s')
    finally:c.close()
