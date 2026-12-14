import sys
from pathlib import Path
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_actual_update_geometry import infer
from vibeweights.abi import ContractError

def test_bounds_enclose_known_parent_and_update_angles():
    p=torch.tensor([10.,-7.,5.],dtype=torch.float64)
    updates={'a':torch.tensor([.1,.2,.3],dtype=torch.float64),
             'b':torch.tensor([.1,-.2,.3],dtype=torch.float64),
             'c':torch.tensor([-.2,.1,.0],dtype=torch.float64)}
    w={k:p+v for k,v in updates.items()};r={k:float(v.norm()/p.norm()) for k,v in updates.items()}
    x=infer(w,r);lo,hi=x['parent_norm_bounds'];assert lo<=float(p.norm())<=hi
    for q in x['pairs']:
        a,b=updates[q['a']],updates[q['b']]
        c=float(a@b/(a.norm()*b.norm()))
        f=float((a+b).square().sum()/(2*(a.square().sum()+b.square().sum())))
        assert q['update_cosine_bounds'][0]<=c<=q['update_cosine_bounds'][1]
        assert q['shared_mean_energy_fraction_bounds'][0]<=f<=q['shared_mean_energy_fraction_bounds'][1]
    assert not x['exact_parent_tensor_available']

def test_inconsistent_norms_refused():
    with pytest.raises(ContractError):infer({'a':torch.ones(2),'b':torch.ones(2)*10},{'a':.01,'b':.01})
