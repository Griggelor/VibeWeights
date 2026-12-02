import numpy as np
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.looped_wsp import SparseMatrix,TorchSparseMatrix,LoopedParityCore


def test_torch_sparse_fp64_matches_original():
    m=SparseMatrix((3,4),np.array([9,0,4,10,3]),np.array([.5,-2.,3.,1.,.25]))
    t=TorchSparseMatrix(m,torch.device('cpu'))
    x=np.array([[1.,2.,3.],[-1.,4.,0.]])
    assert np.array_equal(t.multiply(torch.from_numpy(x)).numpy(),m.multiply(x))
    assert t.values.dtype==torch.float64
    with pytest.raises(ContractError,match='sparse device'):
        t.multiply(torch.from_numpy(x).float())


def test_empty_sparse():
    m=SparseMatrix((3,4),np.array([],dtype=np.int64),np.array([],dtype=np.float64))
    t=TorchSparseMatrix(m,torch.device('cpu'))
    assert torch.equal(t.multiply(torch.ones((2,3),dtype=torch.float64)),torch.zeros((2,4),dtype=torch.float64))


def test_explicit_gpu_never_falls_back(monkeypatch,tmp_path):
    monkeypatch.setattr(torch.cuda,'is_available',lambda:False)
    with pytest.raises(RuntimeError,match='no CPU fallback'):
        LoopedParityCore(tmp_path,device='cuda:0')


def test_cache_budget_before_material_rehydration():
    core=object.__new__(LoopedParityCore)
    # No material attributes: a refusal must precede any access or reload.
    assert core.cache_payload_bytes(3,2)==192
    assert core.cache_payload_bytes(3,0)==0
    for cap in (191,True,-1):
        with pytest.raises(ContractError,match="K/V cache budget"):
            core.forward([2,0,1],cache_budget_bytes=cap)
    with pytest.raises(ContractError,match="recurrence budget"):core.cache_payload_bytes(3,129)
