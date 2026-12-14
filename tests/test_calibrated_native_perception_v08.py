import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_contextual_perception import CALIBRATION,WIDTH,centroid,residual

def test_calibration_fixed_common_direction():
    a=torch.zeros(WIDTH,dtype=torch.float64);a[0]=.8
    v=centroid([a.tolist() for _ in CALIBRATION])
    x=a.clone();x[1]=.3
    y=a.clone();y[1]=-.3
    u,w=(torch.tensor(residual(z.tolist(),v)) for z in (x,y))
    assert abs(float(u[0]))<1e-6 and abs(float(w[0]))<1e-6
    assert float(u@w)<-.99
    assert 0.999<float(u.norm())<=1.
    with pytest.raises(ContractError):residual(v,v)
    with pytest.raises(ContractError):centroid([a.tolist()])
    with pytest.raises(ContractError):residual([float('nan')]*WIDTH,v)
