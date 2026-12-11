import pytest
import torch
from safetensors.torch import save_file,load_file
from vibeweights.abi import ContractError
from vibeweights.native_value_bank import NativeValueBank
from vibeweights.native_value_extension import NativeValueExtension,lift_posterior,value_bank_digest

def parent():
    torch.manual_seed(318)
    a=NativeValueBank(16,3,max_fraction=.25)
    with torch.no_grad():a.values.normal_(0,.1)
    return a.eval().requires_grad_(False)

def extend(a,count=2):
    return NativeValueExtension(a,additional=count,expected_parent_sha256=value_bank_digest(a))

def test_append_only_optimizer_and_exact_old_only():
    a=parent();pin=value_bank_digest(a);e=extend(a)
    before=a.values.detach().clone()
    h=torch.randn(2,7,16)
    p=torch.tensor([[.2,.7,.1,0.],[0.,0.,0.,1.]])
    lifted=lift_posterior(p,2)
    assert lifted.tolist()[1]==[0.,0.,0.,0.,0.,1.]
    old=a(p,h,first_position=3)
    assert torch.equal(e(lifted,h,first_position=3),old)
    assert [n for n,_ in e.named_parameters()]==['new_values']
    opt=torch.optim.AdamW(e.parameters(),lr=.04,weight_decay=.1)
    q=torch.tensor([[0.,0.,0.,1.,0.,0.],[0.,0.,0.,0.,1.,0.]])
    target=torch.randn_like(h)*.05
    target[:,:3]=0
    for _ in range(12):
        opt.zero_grad(set_to_none=True)
        loss=(e(q,h,first_position=3)-target).square().mean()
        loss.backward();opt.step()
    assert torch.count_nonzero(e.new_values)>0
    assert torch.equal(e.parent_values,before)
    assert torch.equal(a.values,before) and value_bank_digest(a)==pin
    assert e.verify_parent()
    assert torch.equal(e(lifted,h,first_position=3),old)

def test_export_cold_material_and_next_extension(tmp_path):
    a=parent();e=extend(a)
    with torch.no_grad():e.new_values.normal_(0,.05)
    b=e.materialize();pin=value_bank_digest(b)
    assert b.slots==5 and not b.training and not b.values.requires_grad
    assert torch.equal(b.values[:3],a.values)
    path=tmp_path/'candidate.safetensors'
    save_file(b.state_dict(),str(path))
    c=NativeValueBank(16,5,max_fraction=.25)
    c.load_state_dict(load_file(str(path)),strict=True)
    c.eval().requires_grad_(False)
    assert value_bank_digest(c)==pin
    h=torch.randn(1,6,16);p=torch.tensor([[.4,.1,.1,.1,.2,.1]])
    assert torch.equal(b(p,h,first_position=2),c(p,h,first_position=2))
    next_e=extend(c,1)
    assert torch.equal(next_e(lift_posterior(p,1),h,first_position=2),
                       c(p,h,first_position=2))
    assert next_e.verify_parent()

def test_pins_bounds_aliases_and_abstention():
    a=parent();e=extend(a)
    with torch.no_grad():a.values.add_(1)
    assert e.verify_parent()  # detached copy, no alias to source
    with pytest.raises(ContractError):
        NativeValueExtension(a,additional=1,expected_parent_sha256=e.parent_sha256)
    with pytest.raises(ContractError):extend(a,62)
    with pytest.raises(ContractError):extend(a.requires_grad_(True))
    with pytest.raises(ContractError):lift_posterior(torch.ones(1,4),2)
    h=torch.randn(1,4,16)
    assert not torch.count_nonzero(e(torch.tensor([[0.,0.,0.,0.,0.,1.]]),h,first_position=1))
    with torch.no_grad():e.parent_values[0,0]+=1
    with pytest.raises(ContractError):e.materialize()
