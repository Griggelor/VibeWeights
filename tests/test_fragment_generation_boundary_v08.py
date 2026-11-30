"""Strict generation boundary for mutation and recombination evidence."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.blind_fragment import observe,validate_experience

def test_post_checkpoint_fragment_experience(tmp_path):
    db=Cooperation(tmp_path/'variant.sqlite')
    try:
        a=AffineSocialCore('a',[[0.]*6]*3,[1.,0.,0.])
        p=SocialPopulation(db,[a],width=1,credit_policy='isolated-activation-v2',
             impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
        oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
        for i in range(16):
            p.run('s',f'train-{i}',[1.],pack_ports([[i+1],[2],[3]]),oracle,oracle_id='usage',all_active=True)
        legacy=observe(db,'s','a',a.artifact_sha256)
        assert len(legacy['sources'])==16 and 'after' not in legacy
        validate_experience(db,legacy)
        proof=observe(db,'s','a',a.artifact_sha256,after_episode='train-7')
        assert len(proof['sources'])==8
        assert {r['episode'] for r in proof['sources']}=={f'train-{i}' for i in range(8,16)}
        validate_experience(db,proof)
        assert observe(db,'s','a',a.artifact_sha256,after_episode='train-8') is None
        with pytest.raises(ContractError,match='boundary missing'):
            observe(db,'s','a',a.artifact_sha256,after_episode='missing')
        row=db.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session='s' AND episode='train-8'").fetchone()
        bad={**proof,'after':{'episode':'train-8','receipt_sha256':row[0]}}
        with pytest.raises(ContractError,match='predates boundary'):validate_experience(db,bad)
        bad={**proof,'after':{**proof['after'],'receipt_sha256':'0'*64}}
        with pytest.raises(ContractError,match='boundary changed'):validate_experience(db,bad)
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-7'")
        with pytest.raises(ContractError,match='boundary integrity'):validate_experience(db,proof)
    finally:db.close()
