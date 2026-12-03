"""Bounded activation stitch, not a general latent semantic ABI.

Fit one affine 1->6 map on two independently supplied embedding anchors.
No graph examples, parity labels, or receiver recurrence in bridge fit.
Graph state stays numeric; no rounding, token IDs, symbolic parity, or
task-specific computation in the bridge execution.
"""
import json
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .factory import digest
from .qwen3_fragments import _hash,_hex,_write
from .looped_wsp import LoopedParityCore
CONTRACT="graph-wsp-activation-stitch-v1"
MODES=("paired","swapped","zero","random")
SEED=152007

def fit(anchors,mode):
    if (mode not in MODES or not isinstance(anchors,torch.Tensor) or anchors.dtype!=torch.float64
        or anchors.device.type!="cpu" or anchors.shape!=(2,6) or not torch.isfinite(anchors).all()):
        raise ContractError("stitch anchors")
    a=anchors.flip(0) if mode=="swapped" else anchors
    # Exact two-point affine interpolation, independent of graph task.
    t={"w":(a[1]-a[0]).clone(),"b":a[0].clone()}
    if mode=="zero":t={k:torch.zeros_like(v) for k,v in t.items()}
    if mode=="random":
        g=torch.Generator().manual_seed(SEED)
        for k,v in sorted(t.items()):
            z=torch.randn(v.shape,dtype=torch.float64,generator=g)
            t[k]=z*(v.square().mean().sqrt()/z.square().mean().sqrt())
    return t

def stage(root,receiver,mode):
    if type(receiver) is not LoopedParityCore or receiver.backend!="torch" or receiver.device.type!="cpu":
        raise ContractError("stitch receiver")
    receiver.assert_live();root=Path(root);root.mkdir(parents=True,exist_ok=False)
    anchors=receiver._dense["emb.tok"][:2].detach().clone()
    t=fit(anchors,mode);save_file(t,str(root/"weights.safetensors"))
    m={"contract":CONTRACT,"mode":mode,"receiver":receiver.provenance["weights_sha256"],
        "anchor_sha256":_hash(anchors.tolist()),"anchor_count":2,"parameters":12,"dtype":"float64",
        "weights_sha256":digest(root/"weights.safetensors"),"seed":SEED if mode=="random" else None}
    sha=_hash(m);_write(root/"manifest.json",{"manifest":m,"sha256":sha});return sha

class Stitch:
    def __init__(self,root,*,expected_sha256,receiver):
        _hex(expected_sha256);self.root=Path(root)
        if type(receiver) is not LoopedParityCore or receiver.backend!="torch" or receiver.device.type!="cpu":
            raise ContractError("stitch receiver")
        receiver.assert_live()
        try:
            path=self.root/"manifest.json"
            if path.stat().st_size>8192:raise ContractError("stitch manifest bound")
            raw=json.loads(path.read_text(encoding="utf-8"));m=raw["manifest"]
            if (set(raw)!={"manifest","sha256"} or raw["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256
                or set(m)!={"contract","mode","receiver","anchor_sha256","anchor_count","parameters","dtype","weights_sha256","seed"}
                or m["contract"]!=CONTRACT or m["mode"] not in MODES or m["receiver"]!=receiver.provenance["weights_sha256"]
                or m["anchor_sha256"]!=_hash(receiver._dense["emb.tok"][:2].tolist())
                or m["anchor_count"]!=2 or m["parameters"]!=12 or m["dtype"]!="float64"
                or m["seed"]!=(SEED if m["mode"]=="random" else None)):
                raise ContractError("stitch identity")
            p=self.root/"weights.safetensors"
            if not 96<=p.stat().st_size<=4096 or digest(p)!=m["weights_sha256"]:raise ContractError("stitch material pin")
            t=load_file(str(p),device="cpu")
            if set(t)!={"w","b"} or any(v.shape!=(6,) or v.dtype!=torch.float64 or not torch.isfinite(v).all() for v in t.values()):
                raise ContractError("stitch tensors")
        except (OSError,ValueError,TypeError,KeyError) as e:raise ContractError("stitch material") from e
        self.t=t;self.m=m;self.sha=expected_sha256;self._tensor_sha=_hash({k:v.tolist() for k,v in t.items()})
    def assert_live(self):
        if (digest(self.root/"weights.safetensors")!=self.m["weights_sha256"] or _hash(self.m)!=self.sha
            or _hash({k:v.tolist() for k,v in self.t.items()})!=self._tensor_sha):
            raise ContractError("stitch live identity")
    @torch.inference_mode()
    def forward(self,state):
        if (not isinstance(state,torch.Tensor) or state.device.type!="cpu" or state.dtype!=torch.float32
            or state.ndim!=1 or not 1<=len(state)<=12 or not torch.isfinite(state).all()):
            raise ContractError("stitch latent source")
        self.assert_live()
        return state.double()[:,None]*self.t["w"][None,:]+self.t["b"][None,:]
