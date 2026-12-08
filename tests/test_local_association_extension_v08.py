import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_span_association import NativeSpanAssociation
from vibeweights.local_association_extension import LocalAssociationExtension

def make():
    torch.manual_seed(322)
    a=NativeSpanAssociation(8,3,width=4,max_span=2).eval().requires_grad_(False)
    b=NativeSpanAssociation(8,2,width=4,max_span=2).eval()
    with torch.no_grad():a.values.normal_(0,.1);b.values.normal_(0,.1)
    return a,b,LocalAssociationExtension(a,b)

def test_old_new_conflict_and_rejection():
    a,b,e=make();s=torch.randn(1,5,8);h=torch.randn(1,7,8)
    a.calibrate(-32.,0.);b.calibrate(32.,0.)
    d,r,i=e.residual(s,h,first_position=4)
    assert r.item()==1 and i.item()<3
    assert torch.equal(d,a.residual(a.scores(s).softmax(-1),h,first_position=4))
    a.calibrate(32.,0.);b.calibrate(-32.,0.)
    d,r,i=e.residual(s,h,first_position=4)
    assert r.item()==2 and 3<=i.item()<5
    assert torch.equal(d,b.residual(b.scores(s).softmax(-1),h,first_position=4))
    a.calibrate(-32.,0.)
    d,r,i=e.residual(s,h,first_position=4)
    assert r.item()==3 and i.item()==5 and not torch.count_nonzero(d)
    a.calibrate(32.,0.);b.calibrate(32.,0.)
    d,r,i=e.residual(s,h,first_position=4)
    assert r.item()==0 and not torch.count_nonzero(d)

def test_new_value_optimizer_cannot_modify_old():
    a,b,e=make();a.calibrate(32.,0.);b.calibrate(-32.,0.);b.freeze_keys()
    s=torch.randn(1,5,8);h=torch.randn(1,7,8)
    old={k:v.clone() for k,v in a.state_dict().items()}
    opt=torch.optim.AdamW([b.values],lr=.02,weight_decay=.1)
    for _ in range(4):
        opt.zero_grad(set_to_none=True)
        d,r,_=e.residual(s,h,first_position=4)
        assert r.item()==2
        d.sum().backward();opt.step()
    assert all(torch.equal(a.state_dict()[k],v) for k,v in old.items())
    assert all(p.grad is None for p in a.parameters())
    assert not torch.count_nonzero(d[:,:4])
    assert torch.all(d.norm(dim=-1)<=.25*h.norm(dim=-1)+1e-6)
    with pytest.raises(ContractError):LocalAssociationExtension(a.requires_grad_(True),b)
