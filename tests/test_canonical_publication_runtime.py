"""Actual SocialPopulation fixture: new canonical profile and exact replay."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_joint import publication_shot
from vibeweights.social_all_active_replay import audit
from vibeweights.social_canonical_ridge_reference import POLICY as CANONICAL
from vibeweights.social_canonical_publication import exact_score,fit
from test_social_native_reception_v08 import Receiver
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID

B={**G,'joint_canonical_publication':1,'publication_shot':1}
def test_canonical_publication_runtime_and_exact_replay():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        def run(ep,learn=True,b=B,x=1.,session='s'):
            return p.run(session,ep,[x],'Which result?',classified_feedback,oracle_id=OID,all_active=True,learn=learn,text_budget=b)
        first=run('p1')
        u=first['native_text']['communication']['updates']
        assert u and all(x['fit']['policy']==CANONICAL and x['fit']['observations']==1 for x in u)
        ep=next('p2-'+str(i) for i in range(1000) if publication_shot('s','p2-'+str(i),'b'))
        second=run(ep,x=-1.)
        assert second['native_text']['communication']['updates']
        assert any(x['fit']['history_sources'] for x in second['native_text']['communication']['updates'])
        held=run('held',False)
        assert not held['updates'] and not held['native_text']['communication']['updates']
        strict=audit(c.db,'s');portable=audit(c.db,'s',portable_scores=True)
        assert strict['final_heads']==portable['final_heads'] and strict['episodes']==3
        assert strict['native_calls']==len(trace)
        n=len(trace)
        with pytest.raises(ContractError):run('mixed',False,b=G)
        assert len(trace)==n
        with pytest.raises(ContractError):run('invalid',False,b={**B,'joint_stratified_publication':1})
        assert len(trace)==n
        c.db.execute('SAVEPOINT corrupt')
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE session='s' AND revision=1")
        with pytest.raises(ContractError):audit(c.db,'s')
        c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s')==strict
        c.db.execute('SAVEPOINT corrupt')
        c.db.execute("DELETE FROM social_canonical_publication_profiles_v1 WHERE session='s'")
        with pytest.raises(ContractError):audit(c.db,'s')
        c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s')==strict
        run('legacy',True,b=G,session='legacy')
        n=len(trace)
        with pytest.raises(ContractError):run('mixed',False,session='legacy')
        assert len(trace)==n
    finally:c.close()

def test_canonical_publication_fit_identity_and_exact_score():
    x=torch.tensor([.5,.5]);y=torch.tensor([.5,-.5])
    w,r=fit(x,1.,[(y,-1.,{"revision":1,"head_sha256":"a"*64,"receipt_sha256":"b"*64})])
    assert r['policy']==CANONICAL and r['observations']==2 and r['scanned']==1
    assert exact_score(w,x)>0 and exact_score(w,y)<0
    assert r['history_sources'][0]['revision']==1
