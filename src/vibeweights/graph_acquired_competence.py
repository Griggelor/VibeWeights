"""Bounded additive learned graph competence, with fully owned material.

The supplied readout topology is permutation invariant. Its three affine
coefficients are learned from labeled examples, not compiled from a known
decision formula. The original recurrent/query weights remain exact.
Inference needs only the independent descendant material, not its parent,
training examples, optimizer or an oracle.
"""
import json
import math
import shutil
import tempfile
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .factory import digest
from .environment import identifier
from .qwen3_fragments import _hash,_hex,_write
from .reachability_learned_gates import LearnedReachability,SHAPES,WEIGHT_BYTES,CONTRACT as PARENT
from .reachability_weights import N,STEPS,MAX_BATCH

CONTRACT="graph-acquired-majority-v1"
NORMALIZED_CONTRACT="graph-acquired-majority-pooling-v2"
POOLINGS=("fixed-sum-v1","active-mean-v1","active-mean-size-v1")
SEEDS=(159001,159002,159003)
MODES=("trained","initial","shuffled")
ALL_SHAPES={**SHAPES,"majority.w":(1,2),"majority.b":(1,)}
BYTES=WEIGHT_BYTES+12

def features(state,x):
    if (state.shape!=(len(x),N) or x.shape!=(len(x),180) or state.dtype!=torch.float32
        or not torch.isfinite(state).all()):
        raise ContractError("graph competence features")
    # Fixed generic sum pooling, not a threshold or comparison of counts.
    return torch.stack((state.sum(1),x[:,-N:].sum(1)),dim=1)/N

def pooled_features(state,x,*,pooling):
    if pooling not in POOLINGS:
        raise ContractError("graph competence pooling")
    sums=features(state,x)
    if pooling==POOLINGS[0]:return sums
    # Mean over active positions is generic length normalization, not a
    # compiled majority threshold. The original state and mask channels
    # stay separate; the size-aware control retains the original size input.
    count=sums[:,1]
    if not torch.isfinite(count).all() or not (count>0).all() or not (count<=1).all():
        raise ContractError("graph competence active count")
    return torch.stack((sums[:,0]/count,torch.ones_like(count) if pooling==POOLINGS[1] else count),dim=1)


def fit(x,y,*,seed,mode):
    if (seed not in SEEDS or mode not in MODES or x.shape!=(48,2)
        or x.dtype!=torch.float32 or x.device.type!="cpu" or not torch.isfinite(x).all()
        or type(y) is not list or len(y)!=48 or any(type(v) is not int or v not in (0,1) for v in y)
        or sum(y)!=24):
        raise ContractError("graph competence teacher budget")
    rng=torch.Generator().manual_seed(seed)
    w=torch.nn.Parameter(torch.randn((1,2),dtype=torch.float64,generator=rng)*.1)
    b=torch.nn.Parameter(torch.randn((1,),dtype=torch.float64,generator=rng)*.1)
    a=x.double();labels=torch.tensor(y,dtype=torch.float64)
    initial={"w":w.detach().tolist(),"b":b.detach().tolist()}
    if mode=="shuffled":
        # Every balanced counterfactual pair is reversed; all label counts
        # stay identical. This is a fixed wrong-teacher control.
        labels=1-labels
    calls=0
    if mode!="initial":
        opt=torch.optim.LBFGS([w,b],lr=1,max_iter=128,max_eval=192,
            line_search_fn="strong_wolfe",tolerance_grad=1e-10,tolerance_change=1e-12)
        def closure():
            nonlocal calls
            calls+=1
            if calls>192:raise ContractError("graph competence fit budget")
            opt.zero_grad()
            loss=F.binary_cross_entropy_with_logits(F.linear(a,w,b).flatten(),labels)+.0001*(w.square().sum()+b.square().sum())
            loss.backward();return loss
        opt.step(closure)
    t={"majority.w":w.detach().float(),"majority.b":b.detach().float()}
    if any(not torch.isfinite(v).all() for v in t.values()):raise ContractError("nonfinite competence weights")
    return t,{"initial":initial,"closure_calls":calls,"examples":48,
        "teacher_correct":int(((F.linear(x,t["majority.w"],t["majority.b"]).flatten()>0).long()==labels.long()).sum())}

def stage(root,parent,*,id,seed,mode,teacher_x,teacher_y,teacher_sha256,pooling=POOLINGS[0]):
    identifier(id);_hex(teacher_sha256)
    if type(parent) is not LearnedReachability or parent.m["recipe"]["mode"]!="trained":
        raise ContractError("competence parent")
    parent.assert_live();root=Path(root).resolve()
    if root.exists():raise ContractError("competence output exists")
    new,report=fit(pooled_features(parent.forward(teacher_x,return_state=True),teacher_x,pooling=pooling),teacher_y,seed=seed,mode=mode)
    t={**{k:v.clone() for k,v in parent.t.items()},**new}
    root.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".graph-competence-",dir=root.parent))
    try:
        save_file(t,str(tmp/"weights.safetensors"))
        m={"contract":CONTRACT,"id":id,"parent_sha256":parent.artifact_sha256,
            "parent_weights_sha256":parent.m["weights_sha256"],"seed":seed,"mode":mode,
            "teacher_sha256":teacher_sha256,"fit":report,"weights_sha256":digest(tmp/"weights.safetensors"),
            "file_bytes":(tmp/"weights.safetensors").stat().st_size,"weight_bytes":BYTES,
            "shapes":{k:list(v) for k,v in ALL_SHAPES.items()},"torch_version":str(torch.__version__)}
        if pooling!=POOLINGS[0]:m.update(contract=NORMALIZED_CONTRACT,pooling=pooling)
        sha=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":sha})
        check=AcquiredGraph(tmp,expected_sha256=sha)
        if any(not torch.equal(v,check.t[k]) for k,v in t.items()):raise ContractError("competence reload")
        parent.assert_live();tmp.rename(root);return sha
    finally:
        if tmp.exists():shutil.rmtree(tmp)

class AcquiredGraph:
    def __init__(self,root,*,expected_sha256):
        self.root=Path(root).resolve();_hex(expected_sha256)
        try:
            p=self.root/"manifest.json"
            if p.stat().st_size>32768:raise ContractError("competence manifest bound")
            raw=json.loads(p.read_text(encoding="utf-8"));m=raw["manifest"]
            pooling=m.get("pooling",POOLINGS[0])
            keys={"contract","id","parent_sha256","parent_weights_sha256","seed","mode","teacher_sha256","fit","weights_sha256","file_bytes","weight_bytes","shapes","torch_version"}
            if pooling!=POOLINGS[0]:keys.add("pooling")
            if (set(raw)!={"manifest","sha256"} or raw["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256
                or set(m)!=keys or pooling not in POOLINGS
                or m["contract"]!=(CONTRACT if pooling==POOLINGS[0] else NORMALIZED_CONTRACT) or m["seed"] not in SEEDS or m["mode"] not in MODES
                or m["torch_version"]!=str(torch.__version__) or m["weight_bytes"]!=BYTES
                or m["shapes"]!={k:list(v) for k,v in ALL_SHAPES.items()}):
                raise ContractError("competence material identity")
            identifier(m["id"])
            for k in ("parent_sha256","parent_weights_sha256","teacher_sha256","weights_sha256"):_hex(m[k])
            p=self.root/"weights.safetensors"
            if not BYTES<=m["file_bytes"]<=256*1024 or p.stat().st_size!=m["file_bytes"] or digest(p)!=m["weights_sha256"]:
                raise ContractError("competence material pin")
            t=load_file(str(p),device="cpu")
            if set(t)!=set(ALL_SHAPES) or any(tuple(v.shape)!=ALL_SHAPES[k] or v.dtype!=torch.float32 or not torch.isfinite(v).all() for k,v in t.items()):
                raise ContractError("competence tensor contract")
            if digest(p)!=m["weights_sha256"]:raise ContractError("competence material changed")
        except (OSError,ValueError,TypeError,KeyError) as e:raise ContractError("competence artifact") from e
        self.t=t;self.m=m;self.artifact_sha256=expected_sha256;self.pooling=pooling
        self._tensor_sha={k:_hash(v.tolist()) for k,v in t.items()}
    def assert_live(self):
        if (self.pooling!=self.m.get("pooling",POOLINGS[0]) or digest(self.root/"weights.safetensors")!=self.m["weights_sha256"] or _hash(self.m)!=self.artifact_sha256
            or any(_hash(v.tolist())!=self._tensor_sha[k] for k,v in self.t.items())):
            raise ContractError("competence live material")
    @torch.inference_mode()
    def forward(self,x,*,task="reachability",steps=STEPS):
        if task=="reachability":return LearnedReachability.forward(self,x,steps=steps)
        if task!="majority":raise ContractError("competence task")
        r=LearnedReachability.forward(self,x,steps=steps,return_state=True)
        return F.linear(pooled_features(r,x,pooling=self.pooling),self.t["majority.w"],self.t["majority.b"]).flatten()
    def predict(self,x,*,task="reachability",steps=STEPS):
        return [int(v>(.5 if task=="reachability" else 0.)) for v in self.forward(x,task=task,steps=steps).tolist()]
