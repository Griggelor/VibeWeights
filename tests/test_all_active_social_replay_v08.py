import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_head_replay import POLICY as RIDGE,STRATIFIED_POLICY
from vibeweights.social_all_active_replay import audit
from test_social_native_reception_v08 import Receiver
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,OID,feedback

@pytest.mark.parametrize('head_policy',['online-sgd-v1',RIDGE,STRATIFIED_POLICY])
@pytest.mark.parametrize('joint',[False,True])
def test_exact_all_active_social_material(head_policy,joint):
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64,head_policy=head_policy)
        b=G if joint else {**{k:v for k,v in G.items() if k not in
            ('joint_social','local_communication','resolved_public_semantic_learning')},'resolved_semantic_learning':1}
        def run(ep,learn,oracle=classified_feedback):
            return p.run('s',ep,[1.],'Which result?',oracle,oracle_id=OID,all_active=True,learn=learn,text_budget=b)
        first=run('p1',True);second=run('p2',True);held=run('h',False);n=len(trace)
        result=audit(c.db,'s')
        assert result['episodes']==3 and result['native_calls']==n and result['strict_exact_material']
        assert result['updates']['activation']>0 and result['updates']['invitation']>0
        assert not result['learned_membership_tested'] and len(trace)==n
        for kind in ('activation','invitation'):
            for o,v in result['final_heads'][kind].items():
                w,rev,h=p._head('s',o,'' if kind=='activation' else next(k for k in ('a','b') if k!=o))
                assert v==dict(weights=w.tolist(),revision=rev,sha256=h)
        c.db.execute('SAVEPOINT corrupt')
        c.db.execute("UPDATE social_heads_v1 SET weights='[]' WHERE session='s' AND peer=''")
        with pytest.raises(ContractError,match='exact replayed activation/invitation weight transition'):audit(c.db,'s')
        c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s')==result
    finally:c.close()

def test_blocked_joint_history_replays_zero_material():
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        p.run('s','p',[1.],'Which result?',feedback,oracle_id=OID,all_active=True,text_budget=G)
        assert not any(audit(c.db,'s')['updates'].values())
    finally:c.close()
