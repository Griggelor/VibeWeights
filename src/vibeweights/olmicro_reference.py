"""Experimental bounded, material Olmicro prefix reference.

No HF remote model code. Caller supplies exactly pinned upstream Python
source, checked before importing. CPU FP32 only, no optional FLA kernels.
The first five blocks include 4 recurrent layers + 1 full attention layer.
"""
import copy
import hashlib
import importlib
import json
import sys
from pathlib import Path
import torch
from torch import nn
from safetensors.torch import load_file,save_file
from .abi import ContractError

MODEL="allenai/olmicro-275m-base"
REVISION="7bb974d2687be22a6d3b8f43d82e1c66dab600b9"
CODE_PINS={
 "configuration_olmicro.py":("ca81c9b82680ee1c7fe625b11d153649cb8ddfc5",8604),
 "modeling_olmicro.py":("5311822dcdc1b13be270c5811d739c4fb3b792b0",48232),
}
MAX_TOKENS=64
MAX_STATE_BYTES=128*1024**2
DEPTH=5
STATE_NAMES=("recurrent_states","key_cache","value_cache","conv_states_q","conv_states_k","conv_states_v")
CONTRACT="olmicro-prefix-reference-v1"

def _digest(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        while b:=f.read(1024**2):h.update(b)
    return h.hexdigest()

def verified_reference(package):
    """Import explicit reviewed/pinned local modules, not AutoModel remote code."""
    package=Path(package).resolve()
    if package.name!="pinned_olmicro":raise ContractError("Olmicro package identity")
    if (package/"__init__.py").read_bytes()!=b"":raise ContractError("Olmicro package init")
    for name,(sha,size) in CODE_PINS.items():
        p=package/name
        if p.is_symlink() or p.stat().st_size!=size:raise ContractError("Olmicro code size")
        b=p.read_bytes()
        if hashlib.sha1(f"blob {size}\0".encode()+b).hexdigest()!=sha:
            raise ContractError("Olmicro pinned code hash")
    if any(n=="pinned_olmicro" or n.startswith("pinned_olmicro.") for n in sys.modules):
        raise ContractError("Olmicro reference already imported")
    sys.path.insert(0,str(package.parent))
    try:ref=importlib.import_module("pinned_olmicro.modeling_olmicro")
    finally:sys.path.pop(0)
    if Path(ref.__file__).resolve()!=package/"modeling_olmicro.py" or ref.is_fast_path_available:
        raise ContractError("Olmicro reference requires pinned CPU fallback")
    return ref

def verify_data(root,receipt):
    root=Path(root)
    if receipt["status"]!="PINNED_DATA" or receipt["model"]!=MODEL or receipt["license"]!="apache-2.0":
        raise ContractError("Olmicro source receipt")
    import re
    if not re.fullmatch("[0-9a-f]{40}",receipt["revision"]):
        raise ContractError("Olmicro source revision")
    if not 2<=len(receipt["files"])<=32 or sum(v["bytes"] for v in receipt["files"].values())>2*1024**3:
        raise ContractError("Olmicro source bounds")
    for name,row in receipt["files"].items():
        if Path(name).name!=name or name.endswith(".py"):raise ContractError("Olmicro data only")
        p=root/name
        if not p.is_file() or p.stat().st_size!=row["bytes"] or _digest(p)!=row["sha256"]:
            raise ContractError("Olmicro source file integrity")
    if json.loads((root/"config.json").read_text())!=receipt["config"]:
        raise ContractError("Olmicro source config")

def state_bytes(cache):
    n=0
    for name in STATE_NAMES:
        for t in getattr(cache,name):
            if t is not None:
                if t.device.type!="cpu" or not torch.isfinite(t).all():raise ContractError("Olmicro nonfinite cache")
                n+=t.numel()*t.element_size()
    if n>MAX_STATE_BYTES:raise ContractError("Olmicro state budget")
    return n

class OlmicroPrefix(nn.Module):
    """Independent material embedding, embedding norm and first five blocks."""
    def __init__(self,ref,original_config):
        super().__init__()
        c=copy.deepcopy(original_config)
        c.num_hidden_layers=DEPTH;c.layer_types=list(c.layer_types[:DEPTH])
        if c.layer_types!=["linear_attention"]*4+["full_attention"]:
            raise ContractError("Olmicro prefix layout")
        self.config=c;self.ref=ref
        self.embed_tokens=nn.Embedding(c.vocab_size,c.hidden_size,c.pad_token_id)
        self.embed_norm=ref.OlmicroRMSNorm(c.hidden_size,eps=c.embedding_norm_eps)
        self.layers=nn.ModuleList(
            ref.OlmicroLinearAttentionDecoderLayer(c,i) if kind=="linear_attention"
            else ref.OlmicroAttentionDecoderLayer(c,i) for i,kind in enumerate(c.layer_types))
        self.eval().requires_grad_(False)

    def fresh_cache(self):
        return self.ref.OlmicroDynamicCache(config=self.config)

    @torch.inference_mode()
    def forward(self,tokens,cache=None):
        if (not isinstance(tokens,torch.Tensor) or tokens.device.type!="cpu" or tokens.dtype!=torch.long
            or tokens.ndim!=2 or tokens.shape[0]!=1 or not 1<=tokens.shape[1]<=MAX_TOKENS
            or torch.any(tokens<0) or torch.any(tokens>=self.config.vocab_size)):
            raise ContractError("Olmicro bounded numeric tokens")
        if cache is not None and (type(cache) is not self.ref.OlmicroDynamicCache or cache.layer_types!=self.config.layer_types):
            raise ContractError("Olmicro cache identity")
        past=0 if cache is None else cache.get_seq_length()
        if past+tokens.shape[1]>MAX_TOKENS:raise ContractError("Olmicro token budget")
        if cache is not None:state_bytes(cache)
        embeds=self.embed_tokens(tokens);h=self.embed_norm(embeds*self.config.embed_scale)
        pos=(torch.arange(tokens.shape[1])+past).unsqueeze(0)
        mask=self.ref.create_causal_mask(config=self.config,inputs_embeds=embeds,
            attention_mask=None,past_key_values=cache,position_ids=pos)
        states=[]
        for i,layer in enumerate(self.layers):
            h=layer(h,position_embeddings=None,attention_mask=None if i<4 else mask,
                    position_ids=pos,past_key_values=cache,use_cache=cache is not None)
            if not torch.isfinite(h).all():raise ContractError("Olmicro nonfinite hidden")
            states.append(h)
        if cache is not None:state_bytes(cache)
        return states

    def save_material(self,path):
        save_file({k:v.detach().contiguous() for k,v in self.state_dict().items()},str(path),
                  metadata={"contract":CONTRACT})
        return _digest(path)

    def load_material(self,path,expected_sha256):
        if Path(path).stat().st_size>MAX_STATE_BYTES*8 or _digest(path)!=expected_sha256:
            raise ContractError("Olmicro material digest")
        ts=load_file(str(path),device="cpu");expected=self.state_dict()
        if (set(ts)!=set(expected) or any(t.dtype!=torch.float32 or t.shape!=expected[k].shape or not torch.isfinite(t).all()
                                      for k,t in ts.items())):
            raise ContractError("Olmicro material tensor contract")
        self.load_state_dict(ts,strict=True);self.eval().requires_grad_(False)
