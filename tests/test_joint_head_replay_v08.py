import json
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_joint_head_replay import audit
from test_social_native_reception_v08 import Receiver
from test_resolved_public_semantic_learning_v08 import G,classified_feedback,feedback,OID

@pytest.mark.parametrize('classified',[False,True])
def test_exact_joint_public_material_and_frozen_history(classified):
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        oracle=classified_feedback if classified else feedback
        def run(ep,learn):
            return p.run('s',ep,[1.],'Which result?',oracle,oracle_id=OID,
                all_active=True,text_budget=G,learn=learn)
        first=run('p',True);frozen=run('h',False);n=len(trace)
        result=audit(c.db,'s');portable=audit(c.db,'s',portable_scores=True)
        assert result['native_calls']==first['core_calls']+frozen['core_calls']==n
        assert result['updates']=={k:len(first['native_text'][part]['updates'])
            for k,part in [('publication','communication'),('reception','reception')]}
        assert result['final_heads']==portable['final_heads'] and len(trace)==n
        assert bool(result['updates']['publication'])==bool(result['updates']['reception'])==classified
        assert not result['activation_invitation_replayed']
        if classified:
            for table,kind in [('social_communication_heads_v1','publication'),('social_reception_heads_v1','reception')]:
                c.db.execute('SAVEPOINT corrupt')
                c.db.execute("UPDATE "+table+" SET weights='[]' WHERE session='s'")
                with pytest.raises(ContractError,match='joint '+kind+' weight transition'):audit(c.db,'s')
                c.db.execute('ROLLBACK TO corrupt');c.db.execute('RELEASE corrupt')
        assert audit(c.db,'s')==result
    finally:c.close()

def test_joint_publication_shot_is_replayed():
    from vibeweights.social_native_joint import publication_shot
    c=Cooperation();trace=[]
    try:
        p=SocialPopulation(c,[Receiver('a',trace),Receiver('b',trace)],width=1,
            credit_policy=POLICY,impulse_source_sha256='a'*64)
        b={**G,'publication_shot':1}
        def run(ep,learn=True):
            return p.run('s',ep,[1.],'Which result?',classified_feedback,oracle_id=OID,
                all_active=True,text_budget=b,learn=learn)
        run('first')
        ep=next('shot-'+str(i) for i in range(100) if publication_shot('s','shot-'+str(i),'b'))
        assert run(ep)['native_text']['communication']['decisions']['b']['publication_shot']
        assert audit(c.db,'s')['episodes']==2
    finally:c.close()
