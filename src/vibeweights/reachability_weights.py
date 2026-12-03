"""Bounded analytical DIRECT compiler: a recurrent neural reachability operator.

Input encoding is only adjacency, source and target one-hot, vertex mask.
The execution graph is fixed dense affine/ReLU operations with stored weights.
No oracle, graph traversal, data-dependent Python control flow or training.
Separate experimental artifact, not admitted into Catalog or SocialPopulation.
"""
import json
import random
import re
import shutil
import tempfile
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .qwen3_fragments import _hash,_write

CONTRACT="direct-recurrent-reachability-v1"
RECIPE="binary-message-and-saturating-sum-v1"
N=12
STEPS=N-1
MAX_BATCH=256
MAX_FILE_BYTES=256*1024
SHAPES={
    "message.w":(N*N,N*N+N),"message.b":(N*N,),
    "sum.w":(2*N,N*N+N),"sum.b":(2*N,),
    "clip.w":(N,2*N),"clip.b":(N,),
    "query.w":(N,2*N),"query.b":(N,),
    "read.w":(1,N),"read.b":(1,),
}
PARAMETERS=sum(__import__("math").prod(s) for s in SHAPES.values())
WEIGHT_BYTES=4*PARAMETERS
CONTROL_SEED=143007
VARIANTS=("direct","random","zero")

def encode_input(payload):
    """Only numeric serialization; no label, path, state update or oracle."""
    from .reachability_protocol import decode
    n,e,s,t=decode(payload)
    x=torch.zeros(180,dtype=torch.float32)
    for u,v in e:x[N*u+v]=1.
    x[N*N+s]=1.;x[N*N+N+t]=1.;x[N*N+2*N:N*N+2*N+n]=1.
    return x

def compile_weights(variant="direct"):
    """Truth-table-derived coefficients, not fitted to examples."""
    if variant not in VARIANTS:raise ContractError("reachability recipe variant")
    t={k:torch.zeros(shape,dtype=torch.float32) for k,shape in SHAPES.items()}
    for u in range(N):
        for v in range(N):
            i=N*u+v
            # ReLU(a_uv + r_u - 1) = binary AND.
            t["message.w"][i,i]=1.;t["message.w"][i,N*N+u]=1.
            for j in (v,N+v):t["sum.w"][j,i]=1.
    t["message.b"].fill_(-1.)
    for v in range(N):
        # Include previous state; clip nonnegative integer count at one.
        for j in (v,N+v):t["sum.w"][j,N*N+v]=1.
        t["sum.b"][N+v]=-1.
        t["clip.w"][v,v]=1.;t["clip.w"][v,N+v]=-1.
        t["query.w"][v,v]=1.;t["query.w"][v,N+v]=1.
    t["query.b"].fill_(-1.);t["read.w"].fill_(1.)
    if variant=="zero":
        return {k:torch.zeros_like(v) for k,v in t.items()}
    if variant=="random":
        # Equal parameter shapes and per-tensor RMS, including zero tensors.
        rng=torch.Generator().manual_seed(CONTROL_SEED)
        for k,v in sorted(t.items()):
            rms=v.double().square().mean().sqrt()
            if rms>0:
                z=torch.randn(v.shape,dtype=torch.float64,generator=rng)
                t[k]=(z*(rms/z.square().mean().sqrt())).float()
    return t

def _validate_tensors(t):
    if set(t)!=set(SHAPES) or any(tuple(t[k].shape)!=s or t[k].dtype!=torch.float32
        or not torch.isfinite(t[k]).all() for k,s in SHAPES.items()):
        raise ContractError("reachability weight contract")

def _recipe(variant):
    return {"algorithm":RECIPE,"variant":variant,"origin":"DIRECT" if variant=="direct" else "CONTROL",
        "seed":CONTROL_SEED if variant=="random" else None,"parents":[],"vertices":N,"steps":STEPS,
        "input_abi":"r1-padded-adjacency-source-target-mask-v1",
        "output_abi":"binary-score-v1","torch_version":str(torch.__version__),
        "parameters":PARAMETERS,"weight_bytes":WEIGHT_BYTES,
        "status":"EXPERIMENTAL_NOT_ADMITTED","scope":"standalone formally constructed operator"}

def stage(root,*,id,variant="direct"):
    identifier(id)
    if variant not in VARIANTS:raise ContractError("reachability recipe variant")
    root=Path(root).resolve()
    if root.exists():raise ContractError("reachability artifact exists")
    root.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".direct-reachability-",dir=root.parent))
    try:
        tensors=compile_weights(variant);_validate_tensors(tensors)
        save_file(tensors,str(tmp/"weights.safetensors"))
        m={"contract":CONTRACT,"id":id,"recipe":_recipe(variant),
           "weights_sha256":digest(tmp/"weights.safetensors"),"file_bytes":(tmp/"weights.safetensors").stat().st_size,
           "shapes":{k:list(v) for k,v in SHAPES.items()}}
        sha=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":sha})
        check=ReachabilityWeights(tmp,expected_sha256=sha)
        if not all(torch.equal(check.t[k],v) for k,v in tensors.items()):raise ContractError("reachability staging reload")
        tmp.rename(root);return sha
    finally:
        if tmp.exists():shutil.rmtree(tmp)

class ReachabilityWeights:
    """CPU reference. Fixed graph of dense tensor operators, every step executed."""
    def __init__(self,root,*,expected_sha256):
        self.root=Path(root).resolve()
        if not isinstance(expected_sha256,str) or not re.fullmatch("[0-9a-f]{64}",expected_sha256):
            raise ContractError("reachability expected pin")
        try:
            path=self.root/"manifest.json"
            if path.stat().st_size>16384:raise ContractError("reachability manifest bound")
            raw=json.loads(path.read_text(encoding="utf-8"));m=raw["manifest"]
            if (set(raw)!={"manifest","sha256"} or set(m)!={"contract","id","recipe","weights_sha256","file_bytes","shapes"}
                or raw["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256 or m["contract"]!=CONTRACT
                or m["shapes"]!={k:list(v) for k,v in SHAPES.items()} or m["recipe"]["variant"] not in VARIANTS
                or m["recipe"]!=_recipe(m["recipe"]["variant"])):
                raise ContractError("reachability manifest identity")
            identifier(m["id"])
            p=self.root/"weights.safetensors"
            if (type(m["file_bytes"]) is not int or not WEIGHT_BYTES<=m["file_bytes"]<=MAX_FILE_BYTES
                or p.stat().st_size!=m["file_bytes"] or digest(p)!=m["weights_sha256"]):
                raise ContractError("reachability material identity")
            t=load_file(str(p),device="cpu");_validate_tensors(t)
            if digest(p)!=m["weights_sha256"]:raise ContractError("reachability material changed")
        except (OSError,ValueError,TypeError,KeyError) as e:
            raise ContractError("reachability artifact invalid") from e
        self.m=m;self.artifact_sha256=expected_sha256;self.t=t
        self._tensor_sha256={k:_hash(v.tolist()) for k,v in t.items()}

    def assert_live(self):
        # Explicit outside the measured forward; no disk reads inside inference.
        if (digest(self.root/"weights.safetensors")!=self.m["weights_sha256"]
            or _hash(self.m)!=self.artifact_sha256
            or any(_hash(v.tolist())!=self._tensor_sha256[k] for k,v in self.t.items())):
            raise ContractError("reachability live identity")

    @torch.inference_mode()
    def forward(self,x,*,steps=STEPS,return_state=False):
        if (type(return_state) is not bool or type(steps) is not int or not 1<=steps<=STEPS or not isinstance(x,torch.Tensor)
            or x.device.type!="cpu" or x.dtype!=torch.float32 or x.ndim!=2
            or not 1<=len(x)<=MAX_BATCH or x.shape[1]!=180 or not ((x==0)|(x==1)).all()):
            raise ContractError("reachability neural input")
        a=x[:,:N*N];r=x[:,N*N:N*N+N];q=x[:,N*N+N:N*N+2*N];mask=x[:,N*N+2*N:]
        if (not (r.sum(1)==1).all() or not (q.sum(1)==1).all() or (r*q).any()
            or (r>mask).any() or (q>mask).any()
            or (a.reshape(-1,N,N)>mask[:,:,None]*mask[:,None,:]).any()):
            raise ContractError("reachability input mask/query")
        def affine(key,z):return F.linear(z,self.t[key+".w"],self.t[key+".b"])
        for _ in range(steps):
            msg=F.relu(affine("message",torch.cat((a,r),dim=1)))
            counts=F.relu(affine("sum",torch.cat((msg,r),dim=1)))
            r=affine("clip",counts)*mask
        if return_state:
            if not torch.isfinite(r).all():raise ContractError("graph nonfinite latent state")
            return r
        score=affine("read",F.relu(affine("query",torch.cat((r,q),dim=1)))).squeeze(1)
        if not torch.isfinite(score).all():raise ContractError("reachability nonfinite output")
        return score

    def predict(self,x,*,steps=STEPS):
        return [int(v>.5) for v in self.forward(x,steps=steps).tolist()]

    def workload(self,*,batch,steps=STEPS):
        if type(batch) is not int or not 1<=batch<=MAX_BATCH or type(steps) is not int or not 1<=steps<=STEPS:
            raise ContractError("reachability work bound")
        recurrent=sum(self.t[k].numel() for k in ("message.w","sum.w","clip.w"))
        readout=sum(self.t[k].numel() for k in ("query.w","read.w"))
        return {"dense_multiply_accumulates":batch*(steps*recurrent+readout),"steps":steps,
                "weight_bytes":WEIGHT_BYTES,"scope":"explicit dense MAC count and owned weight payload; not measured time or peak"}
