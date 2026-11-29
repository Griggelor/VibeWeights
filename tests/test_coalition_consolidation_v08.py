import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.coalition_consolidation import request_group,validate_group,fit_readout

def test_local_group_proof_and_frozen_exclusion(tmp_path):
    db=Cooperation(tmp_path/'group.sqlite')
    try:
        a=AffineSocialCore('a',[[0.,2.,0.,0.,0.,0.],[0.]*6,[0.]*6],[-1.,0.,0.])
        b=AffineSocialCore('b',[[0.]*6,[0.,0.,0.,2.,0.,0.],[0.]*6],[0.,-1.,0.])
        p=SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2',
             impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
        for i in range(32):
            payload=pack_ports([[i%2],[(i//2)%2],[i]])
            target=(float(2*(i%2)-1),float(2*((i//2)%2)-1),0.)
            oracle=lambda v,t=target:(v==t,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,t))/2))
            r=p.run('s',f'train-{i}',[1.],payload,oracle,oracle_id='usage',all_active=True)
            assert r['verified']
        proof=request_group(db,'s','a',oracle_id='usage',seed=7)
        assert proof is not None and [q['owner'] for q in proof['parents']]==['a','b']
        assert len(proof['training'])==28 and len(proof['calibration'])==4
        assert validate_group(db,proof)==proof['training']+proof['calibration']
        from types import SimpleNamespace
        from vibeweights.coalition_consolidation import stage_consolidation
        # Diagnostic-only fit uses real receipt proof but analytic fixture
        # features, not a native competence claim.
        pool=SimpleNamespace(store=SimpleNamespace(config=SimpleNamespace(num_hidden_layers=2)),
            features=lambda plan,payload,n,mode:torch.tensor([float(payload[1]),float(payload[3])]))
        d=stage_consolidation(db,pool,proof,tmp_path/'diagnostic',id='diagnostic',plan=[[0,1]],seed=7,diagnostic_only=True)
        assert d['status']=='CALIBRATED_DIAGNOSTIC' and d['manifest'] is None
        assert not (tmp_path/'diagnostic').exists()
        assert request_group(db,'s','a',oracle_id='different',seed=7) is None
        bad={**proof,'calibration':proof['training'][:4]}
        with pytest.raises(ContractError):validate_group(db,bad)
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-0'")
        with pytest.raises(ContractError,match='receipt integrity'):validate_group(db,proof)
    finally:db.close()

def test_ridge_consolidation_signed_all_coordinates():
    x=torch.tensor([[float(i%2),float((i//2)%2)] for i in range(16)])
    y=torch.cat((2*x-1,torch.zeros(len(x),1)),dim=1)
    w,b,r=fit_readout(x,y,x[:4],y[:4])
    assert w.shape==(3,2) and b.shape==(3,)
    assert r=={'training_cases':16,'training_passed':16,'calibration_cases':4,'calibration_passed':4}
