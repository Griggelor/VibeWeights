"""Separate immutable experimental Q8 block material; no social admission."""
import json
from pathlib import Path
import torch
from torch import nn
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .factory import digest
from .qwen3_fragments import FragmentStore,DecoderSpan,_hf,_hash,_write,_hex
from .q8_linear import Q8Linear,GROUP,TILE

CONTRACT="qwen3-q8-material-block-v1"
LIMIT=128*1024**2

def _source(store,index):
    if not isinstance(store,FragmentStore) or type(index) is not int or not 0<=index<store.config.num_hidden_layers:
        raise ContractError("Q8 source block")
    return {"store_sha256":_hash(store.manifest),"block_sha256":store.manifest["blocks"][index]["sha256"],"index":index}

def _linear_layout(layer):
    return [(name,m) for name,m in layer.named_modules() if type(m) is nn.Linear]

def _replace(layer,name,module):
    parent,_,key=name.rpartition(".")
    setattr(layer.get_submodule(parent) if parent else layer,key,module)

def quantize_span(span):
    if span.stop-span.start!=1:raise ContractError("Q8 single block")
    layer=span.layers[0]
    layout=_linear_layout(layer)
    if len(layout)!=7:raise ContractError("Q8 linear coverage")
    for name,m in layout:_replace(layer,name,Q8Linear.from_linear(m,device=span.device))
    return span

def stage_q8_block(store,index,root):
    source=_source(store,index)
    if store.device.type!="cpu":raise ContractError("Q8 staging requires explicit CPU source")
    root=Path(root);root.mkdir(parents=True,exist_ok=False)
    span=quantize_span(store.load_span(index,index+1))
    tensors={k:v.detach().cpu().contiguous() for k,v in span.layers[0].state_dict().items()}
    path=root/"block.safetensors";save_file(tensors,str(path))
    manifest={"contract":CONTRACT,"experimental_only":True,"source":source,"group":GROUP,"tile":TILE,
              "file_sha256":digest(path),"file_bytes":path.stat().st_size,
              "payload_bytes":sum(v.numel()*v.element_size() for v in tensors.values())}
    identity=_hash(manifest);_write(root/"manifest.json",{"manifest":manifest,"sha256":identity})
    return identity

def inspect_q8_block(store,index,root,*,expected_sha256):
    """Verify pinned material metadata and file bytes without tensor allocation."""
    source=_source(store,index);_hex(expected_sha256);root=Path(root)
    mpath=root/"manifest.json";path=root/"block.safetensors"
    if (not mpath.is_file() or mpath.is_symlink() or mpath.stat().st_size>65536 or not path.is_file()
        or path.is_symlink() or path.stat().st_size>LIMIT):
        raise ContractError("Q8 material files")
    e=json.loads(mpath.read_text(encoding="utf-8"));m=e["manifest"]
    if (set(e)!={"manifest","sha256"} or e["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256
        or set(m)!={"contract","experimental_only","source","group","tile","file_sha256","file_bytes","payload_bytes"}
        or m["contract"]!=CONTRACT or m["experimental_only"] is not True or m["source"]!=source
        or m["group"]!=GROUP or m["tile"]!=TILE or m["file_bytes"]!=path.stat().st_size or m["file_sha256"]!=digest(path)):
        raise ContractError("Q8 material identity")
    if type(m['payload_bytes']) is not int or not 0<m['payload_bytes']<=m['file_bytes']:
        raise ContractError('Q8 material payload')
    return m


def load_q8_block(store,index,root,*,expected_sha256):
    m=inspect_q8_block(store,index,root,expected_sha256=expected_sha256)
    path=Path(root)/'block.safetensors'
    t=load_file(str(path));payload=sum(v.numel()*v.element_size() for v in t.values())
    if payload!=m["payload_bytes"]:raise ContractError("Q8 material payload")
    _,_,Layer,_,_=_hf()
    # Reconstruct the architecture on meta; never load the FP32 block file.
    with torch.device("meta"):layer=Layer(store.config,index)
    layout=_linear_layout(layer)
    if len(layout)!=7:raise ContractError("Q8 linear layout")
    fp={k:v for k,v in layer.state_dict().items() if not any(k.startswith(name+".") for name,_ in layout)}
    expected=set(fp)
    for name,linear in layout:
        keys=[name+".packed",name+".scales"]
        if linear.bias is not None:keys.append(name+".bias")
        expected.update(keys)
        if not all(k in t for k in keys):raise ContractError("Q8 material tensor coverage")
        q=Q8Linear(t[keys[0]],t[keys[1]],None if len(keys)==2 else t[keys[2]],device=store.device)
        if (q.in_features,q.out_features)!=(linear.in_features,linear.out_features):
            raise ContractError("Q8 material linear shape")
        _replace(layer,name,q)
    if set(t)!=expected:raise ContractError("Q8 material tensor coverage")
    for key,v in fp.items():
        if t[key].shape!=v.shape or t[key].dtype!=torch.float32 or not torch.isfinite(t[key]).all():
            raise ContractError("Q8 material FP32 tensor")
    state={k:v.to(store.device) for k,v in t.items()}
    layer.load_state_dict(state,strict=True,assign=True)
    layer.eval().requires_grad_(False)
    if (any(v.device!=store.device for v in layer.state_dict().values())
        or sum(v.numel()*v.element_size() for v in layer.state_dict().values())!=payload):
        raise ContractError("Q8 material device/payload")
    return DecoderSpan(store.config,[layer],index,index+1,store.device,store.max_tokens)
