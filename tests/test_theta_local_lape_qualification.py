from pathlib import Path
import sys
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_local_lape_qualification as p


def test_pins():
    x=p.pins()
    assert sum(v['bytes'] for n,v in x['files'].items() if n.endswith('.safetensors'))==15134634568
    assert len(x['theta']['files'])==3


def test_prefix():
    v=torch.arange(4096,dtype=torch.float32)
    a=p.normalized_prefix(v)
    assert a.shape==(512,) and float(a.norm())==pytest.approx(1.)
    with pytest.raises(ValueError):p.normalized_prefix(torch.zeros(4096))
    with pytest.raises(ValueError):p.normalized_prefix(torch.ones(10))


def test_exact_token_contract_and_pool():
    ids=torch.tensor([[7,8,151643]])
    mask=torch.ones_like(ids)
    assert p.token_contract({'input_ids':ids,'attention_mask':mask})==[7,8,151643]
    with pytest.raises(ValueError):p.token_contract({'input_ids':torch.tensor([[7,151645]]),'attention_mask':torch.ones(1,2)})
    h=torch.zeros(1,3,4096);h[0,-1,0]=1
    assert p.last_pool(h,mask)[0,0]==1
    with pytest.raises(ValueError):p.last_pool(h,torch.tensor([[1,1,0]]))
