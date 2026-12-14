import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_reception import head
from vibeweights.social_revisions import history
from vibeweights.qwen3_fragments import _hash
from test_social_native_reception_v08 import Receiver,B

def test_additive_reception_birth_is_atomic_independent_and_not_inherited_experience():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def oracle(values):
            ok='correct' in values and not any(v in ('false','misleading') for v in values)
            return ok,1. if ok else -1. if 'false' in values else 0.
        p.run('s','practice',[1.],'Which result?',oracle,oracle_id='fixture',
              all_active=True,text_budget=B)
        w,rev,digest=head(c.db,'s','a',134)
        assert rev==1
        spec=_hash(p.spec)
        child=Receiver('c',trace)
        bad={'c':dict(parent='a',expected_parent_head_sha='0'*64,delta=[0.]*134)}
        with pytest.raises(ContractError,match='stale or unlearned'):
            p.extend('s',[child],expected_sha=spec,allow_reference=True,reception_births=bad)
        assert history(c.db,'s')[-1][1]==spec
        delta=[.125]+[0.]*133
        good={'c':dict(parent='a',expected_parent_head_sha=digest,delta=delta)}
        q=p.extend('s',[child],expected_sha=spec,allow_reference=True,reception_births=good)
        cw,cr,cs=head(c.db,'s','c',134)
        assert cr==0 and cs and cs!=digest
        assert torch.equal(cw,w+torch.tensor(delta))
        assert torch.equal(head(c.db,'s','a',134)[0],w)
        assert head(c.db,'s','a',134)[1:]==(rev,digest)
        assert not c.db.execute("SELECT 1 FROM social_reception_heads_v1 WHERE owner='c'").fetchone()
        assert len(history(c.db,'s'))==2 and q.cores['c'] is child
        c.db.execute("DELETE FROM social_reception_seeds_v1 WHERE owner='c'")
        c.db.commit()
        with pytest.raises(ContractError,match='seed anchor missing'):head(c.db,'s','c',134)
    finally:c.close()
