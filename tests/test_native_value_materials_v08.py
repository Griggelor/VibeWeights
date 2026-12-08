import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.factory import Catalog
from vibeweights.native_value_bank import NativeValueBank
from vibeweights.native_value_extension import NativeValueExtension,value_bank_digest
from vibeweights.native_value_materials import NativeValueMaterials

CORE='a'*64;PRACTICE='b'*64;SITE=18

def root():
    torch.manual_seed(319)
    a=NativeValueBank(16,3,max_fraction=.25)
    with torch.no_grad():a.values.normal_(0,.1)
    return a.eval().requires_grad_(False)

def append(a,n):
    e=NativeValueExtension(a,additional=n,expected_parent_sha256=value_bank_digest(a))
    with torch.no_grad():e.new_values.normal_(0,.1)
    return e.materialize()

def stage(store,a,parent=None,practice=PRACTICE,site=SITE):
    return store.stage(a,backbone_sha256=CORE,target_layer=site,practice_sha256=practice,parent=parent)

def restore(store,sha):
    return store.restore(sha,expected_backbone_sha256=CORE,target_layer=SITE)

def test_cold_chain_and_no_admission(tmp_path):
    c=Catalog(tmp_path);s=NativeValueMaterials(c);a=root()
    one=stage(s,a);assert stage(s,a)==one
    b=append(a,2);two=stage(s,b,one,'c'*64)
    d=append(b,1);three=stage(s,d,two,'d'*64)
    assert s.receipt(three)['parent']==two and s.receipt(three)['status']=='STAGED_RESEARCH'
    assert c.list()==[]
    c.db.close()
    c=Catalog(tmp_path);s=NativeValueMaterials(c)
    cold=restore(s,three)
    assert value_bank_digest(cold)==value_bank_digest(d)
    assert torch.equal(cold.values[:3],a.values)
    h=torch.randn(1,8,16);p=torch.tensor([[.1,.2,.1,.2,.2,.1,.1]])
    assert torch.equal(cold(p,h,first_position=3),d(p,h,first_position=3))
    assert c.list()==[]

def test_refuse_changed_prefix_wrong_site_and_nonappend(tmp_path):
    c=Catalog(tmp_path);s=NativeValueMaterials(c);a=root();one=stage(s,a)
    b=append(a,1)
    with torch.no_grad():b.values[0,0]+=1
    with pytest.raises(ContractError):stage(s,b,one)
    with pytest.raises(ContractError):stage(s,append(a,1),one,site=23)
    with pytest.raises(ContractError):stage(s,a,one)
    with pytest.raises(ContractError):stage(s,a.requires_grad_(True))
    with pytest.raises(ContractError):s.restore(one,expected_backbone_sha256='e'*64,target_layer=SITE)
    assert c.db.execute('SELECT count(*) FROM native_value_materials_v1').fetchone()==(1,)
    assert c.list()==[]

def test_ancestor_corruption_invalidates_descendant(tmp_path):
    c=Catalog(tmp_path);s=NativeValueMaterials(c);a=root();one=stage(s,a)
    two=stage(s,append(a,1),one)
    path=tmp_path/(s.receipt(one)['file_sha256']+'.safetensors')
    path.write_bytes(b'changed')
    with pytest.raises(ContractError):restore(s,two)
    assert c.list()==[]
