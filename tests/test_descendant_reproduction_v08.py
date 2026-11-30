"""Generation boundary must exclude every pre-checkpoint cooperation."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.coalition_consolidation import request_group,validate_group

def test_post_checkpoint_evidence_and_strict_validation(tmp_path):
    db=Cooperation(tmp_path/'lineage.sqlite')
    try:
        a=AffineSocialCore('a',[[0.,2.,0.,0.,0.,0.],[0.]*6,[0.]*6],[-1.,0.,0.])
        b=AffineSocialCore('b',[[0.]*6,[0.,0.,0.,2.,0.,0.],[0.]*6],[0.,-1.,0.])
        p=SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2',
             impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
        for i in range(48):
            payload=pack_ports([[i%2],[(i//2)%2],[i]])
            target=(float(2*(i%2)-1),float(2*((i//2)%2)-1),0.)
            oracle=lambda v,t=target:(v==t,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,t))/2))
            assert p.run('s',f'train-{i}',[1.],payload,oracle,oracle_id='usage',all_active=True)['verified']
        legacy=request_group(db,'s','a',oracle_id='usage',seed=7)
        assert legacy is not None and 'after' not in legacy
        proof=request_group(db,'s','a',oracle_id='usage',seed=7,after_episode='train-31')
        assert proof is not None and [q['owner'] for q in proof['parents']]==['a','b']
        assert len(proof['training'])==12 and len(proof['calibration'])==4
        assert {r['episode'] for r in validate_group(db,proof)}=={f'train-{i}' for i in range(32,48)}
        assert request_group(db,'s','a',oracle_id='usage',seed=7,after_episode='train-32') is None
        with pytest.raises(ContractError,match='boundary missing'):
            request_group(db,'s','a',oracle_id='usage',seed=7,after_episode='absent')
        later=request_group(db,'s','a',oracle_id='usage',seed=7,after_episode='train-30')
        # Make a valid later boundary receipt but attach it to the earlier proof.
        row=db.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session='s' AND episode='train-32'").fetchone()
        bad={**proof,'after':{'episode':'train-32','receipt_sha256':row[0]}}
        with pytest.raises(ContractError,match='predates boundary'):validate_group(db,bad)
        bad={**proof,'after':{**proof['after'],'receipt_sha256':'0'*64}}
        with pytest.raises(ContractError,match='boundary changed'):validate_group(db,bad)
        assert later is not None and validate_group(db,later)
        assert validate_group(db,legacy)
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-31'")
        with pytest.raises(ContractError,match='boundary integrity'):validate_group(db,proof)
    finally:db.close()
