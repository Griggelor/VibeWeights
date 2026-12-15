import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_communication import head
from vibeweights.social_publication_stratified import fit
from vibeweights.social_publication_replay import audit
from test_social_native_text_v08 import Peer,B,oracle

def test_stratified_fit_preserves_distinct_rare_observation_without_fabrication():
    rare=torch.tensor([1.,0.]);neg=torch.tensor([0.,1.])
    w,r=fit(neg,-1.,[(neg,-1.,{'revision':2}),(rare,1.,{'revision':1})])
    assert float(w@rare)>0 and float(w@neg)<0
    assert r['sign_counts']=={'-1':1,'0':0,'1':1}
    w,r=fit(neg,-1.,[(neg,-1.,{'revision':1})])
    assert r['sign_counts']['1']==0 and float(w@rare)==0.

def test_actual_reference_publication_fit_and_exact_history():
    c=Cooperation()
    try:
        p,q=Peer('a','correct'),Peer('b','false')
        pop=SocialPopulation(c,[p,q],width=1,credit_policy=POLICY,impulse_source_sha256='a'*64)
        budget={**B,'max_members':2,'causal_social_credit':1,'local_communication':1,'stratified_publication':1}
        for ep,learn in [('p1',True),('p2',True),('p3',True),('h',False)]:
            v=pop.run('s',ep,[1.],'New question?',oracle,oracle_id='fixture',all_active=True,learn=learn,text_budget=budget)
            if learn:
                assert all(u['fit']['policy']=='local-publication-stratified-ridge-v1' for u in v['native_text']['communication']['updates'])
        r=audit(c.db,'s');assert r['updates']==6 and r['native_calls']==8
        for k in ('a','b'):
            w,rev,h=head(c.db,'s',k,67)
            assert r['final_heads'][k]==dict(weights=w.tolist(),revision=rev,sha256=h)
        assert not v['native_text']['communication']['updates']
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE owner='b' AND revision=1")
        c.db.commit()
        with pytest.raises(ContractError):audit(c.db,'s')
    finally:c.close()
