"""Joint sign-balanced local publication fit; actual public history only."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_joint import publication_shot
from vibeweights.social_all_active_replay import audit
from test_social_native_reception_v08 import Receiver
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID

def test_joint_stratified_local_history_exact_and_frozen():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        B={**G,'joint_stratified_publication':1,'publication_shot':1}
        def run(ep,learn=True,b=B,x=1.):
            return p.run('s',ep,[x],'Which result?',classified_feedback,oracle_id=OID,all_active=True,learn=learn,text_budget=b)
        first=run('p1')
        u=first['native_text']['communication']['updates']
        assert u and all(x['fit']['observations']==1 for x in u)
        ep=next('p2-'+str(i) for i in range(1000) if publication_shot('s','p2-'+str(i),'b'))
        second=run(ep,x=-1.)
        assert second['native_text']['communication']['updates']
        held=run('held',False)
        assert not held['updates'] and not held['native_text']['communication']['updates']
        strict=audit(c.db,'s');portable=audit(c.db,'s',portable_scores=True)
        assert strict['final_heads']==portable['final_heads'] and strict['episodes']==3
        assert strict['native_calls']==len(trace)
        c.db.execute('SAVEPOINT corrupt')
        c.db.execute("UPDATE social_communication_heads_v1 SET weights='[]' WHERE session='s' AND revision=1")
        with pytest.raises(ContractError):audit(c.db,'s')
        c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s')==strict
        with pytest.raises(ContractError,match='explicit native text budget'):
            run('invalid',False,b={**B,'consented_publication_control':1})
    finally:c.close()
