import json
import shutil
import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_full_material import stage,verify,restore_into,state_sha,file_sha

class TinyNative(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding=torch.nn.Embedding(8,4)
        self.head=torch.nn.Linear(4,8,bias=False)
        self.head.weight=self.embedding.weight
        self.register_buffer('counter',torch.tensor(7,dtype=torch.int64))
    def forward(self,x):return self.head(self.embedding(x))
def source_meta(tmp,model):
    src=tmp/'source';src.mkdir()
    for n in ('config.json','generation_config.json','tokenizer_config.json','tokenizer.json','LICENSE'):
        (src/n).write_text('{}')
    # A parent checkpoint is deliberately not copied into the full child.
    (src/'model.safetensors').write_bytes(b'parent fixture')
    return src,dict(model_class=type(model).__name__,state_sha256=state_sha(model),
                    repo='fixture/tiny',revision='fixture',files={p.name:file_sha(p) for p in src.iterdir()})
def test_complete_owned_material_no_parent_fallback(tmp_path):
    torch.manual_seed(505)
    parent=TinyNative().eval().requires_grad_(False)
    src,source=source_meta(tmp_path,parent)
    import copy
    child=copy.deepcopy(parent)
    with torch.no_grad():child.embedding.weight[0].add_(.125)
    expected=state_sha(child);out=tmp_path/'child'
    digest=stage(child,source,src,out,owner='child-505',expected_state=expected)
    manifest=verify(out,digest)
    assert manifest['full_material_owned'] and not manifest['parent_weight_fallback']
    assert manifest['state_sha256']==expected and manifest['parent_state_sha256']==source['state_sha256']
    assert set(manifest['tensors'])==set(child.state_dict())
    assert manifest['payload_bytes']==sum(x.numel()*x.element_size() for x in child.state_dict().values())
    assert not (out/'metadata'/'model.safetensors').exists()
    shutil.rmtree(src)
    restored=TinyNative().eval().requires_grad_(False)
    restore_into(restored,out,digest)
    assert state_sha(restored)==expected
    assert restored.embedding.weight.data_ptr()!=child.embedding.weight.data_ptr()
    assert state_sha(parent)==source['state_sha256']
    x=torch.tensor([[0,1,2]])
    assert torch.equal(restored(x),child(x))
    assert not manifest['admission']
def test_tampering_refused_before_restore(tmp_path):
    model=TinyNative().eval().requires_grad_(False)
    src,source=source_meta(tmp_path,model)
    out=tmp_path/'child';digest=stage(model,source,src,out,owner='clone-505',expected_state=state_sha(model))
    m=verify(out,digest);p=out/'weights'/next(iter(m['tensors'].values()))['file']
    raw=p.read_bytes();p.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
    other=TinyNative().eval().requires_grad_(False);before=state_sha(other)
    with pytest.raises(ContractError):restore_into(other,out,digest)
    assert state_sha(other)==before
