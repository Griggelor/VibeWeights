import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.adapter_constructor import AdapterConstructor,signature,propose,make_candidate,candidate_residual,ACTIONS

def test_local_cost_learning_and_authorized_proposal():
    torch.manual_seed(300);e=AdapterConstructor()
    x=torch.tensor([[0.]*8,[1.]*8]);y=torch.tensor([[0.,1.,1.,1.],[1.,1.,0.,1.]])
    opt=torch.optim.Adam(e.parameters(),lr=.03)
    for _ in range(100):
        opt.zero_grad();loss=(e.costs(x)-y).square().mean();loss.backward();opt.step()
    assert propose(e,tuple(x[0].tolist()))['action']=='skip'
    assert propose(e,tuple(x[1].tolist()))['action']=='raw32'
    assert propose(e,tuple(x[1].tolist()),allowed=('skip',))['action']=='skip'
    assert propose(e,tuple(x[1].tolist()))['verified'] is False
    with pytest.raises(ContractError):propose(e,tuple(x[0].tolist()),allowed=('raw8',))

def test_diagnostics_and_candidate_shapes():
    s=torch.randn(1,4,32);p=torch.randn_like(s);d=torch.zeros_like(s)
    f=signature([(s,p,d)])
    assert len(f)==8 and f[-1]==1 and f[4]==0
    assert not torch.count_nonzero(candidate_residual('skip',None,s,p))
    for action in ACTIONS[1:]:
        a=make_candidate(action,32,32)
        assert not torch.count_nonzero(candidate_residual(action,a,s,p))
    with pytest.raises(ContractError):signature([(s,p,d[:,:,:2])])
