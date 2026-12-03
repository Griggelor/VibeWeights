"""Bounded TRAINED local neural rules, compiled into a fixed recurrent topology.

The learner receives only finite labeled local rule examples, not graph
examples, answer traces or DIRECT coefficients. The topology is given.
Binary threshold activation makes learned local decisions composable.
No teacher, fit, oracle or graph traversal in the deployed forward path.
"""
import json
import math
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
from .reachability_weights import N,STEPS,MAX_BATCH

CONTRACT="trained-recurrent-local-gates-v1"
RULE="shared-affine-threshold-v1"
SEEDS=(144001,144002,144003)
MODES=("trained","initial","shuffled")
REG=.001
MAX_ITER=64
MAX_EVAL=96
SHAPES={"message.w":(N*N,N*N+N),"message.b":(N*N,),
        "sum.w":(N,N*N+N),"sum.b":(N,),
        "query.w":(N,2*N),"query.b":(N,),
        "read.w":(1,N),"read.b":(1,)}
PARAMETERS=sum(math.prod(s) for s in SHAPES.values())
WEIGHT_BYTES=4*PARAMETERS

def teacher_examples():
    """Explicit local teacher, distinct from graph evaluation. No graph labels."""
    return {"message":[{"x":[a,b],"y":int(a and b)} for a in (0,1) for b in (0,1)],
            "sum":[{"x":[c],"y":int(c>0)} for c in range(N+1)]}

def _validate_examples(data):
    if type(data) is not dict or set(data)!={"message","sum"}:
        raise ContractError("local teacher contract")
    for key,expected in (("message",[(a,b) for a in (0,1) for b in (0,1)]),("sum",[(c,) for c in range(N+1)])):
        rows=data[key]
        if (type(rows) is not list or len(rows)!=len(expected) or
            any(type(r) is not dict or set(r)!={"x","y"} or type(r["x"]) is not list
                or any(type(v) is not int for v in r["x"]) or type(r["y"]) is not int or r["y"] not in (0,1) for r in rows)
            or [tuple(r["x"]) for r in rows]!=expected or {r["y"] for r in rows}!={0,1}):
            raise ContractError("local teacher examples")

def fit_rules(data,*,seed,mode="trained"):
    """Generic regularized affine classifier fit, fixed full-batch budget."""
    _validate_examples(data)
    if type(seed) is not int or seed not in SEEDS or mode not in MODES:raise ContractError("local rule fit")
    rules={};reports={};rng=torch.Generator().manual_seed(seed)
    for key,rows in data.items():
        x=torch.tensor([r["x"] for r in rows],dtype=torch.float64)
        truth=torch.tensor([r["y"] for r in rows],dtype=torch.float64)
        y=truth.clone()
        if mode=="shuffled":
            # Swap the positive label at (1,1) to (0,0), and the negative
            # count label at 0 to count12. Same label counts, wrong teacher.
            y[0],y[-1]=truth[-1],truth[0]
        w=torch.nn.Parameter(torch.randn(x.shape[1],dtype=torch.float64,generator=rng)*.1)
        b=torch.nn.Parameter(torch.randn((),dtype=torch.float64,generator=rng)*.1)
        initial={"w":w.detach().tolist(),"b":float(b.detach())}
        calls=0
        if mode!="initial":
            opt=torch.optim.LBFGS([w,b],lr=1,max_iter=MAX_ITER,max_eval=MAX_EVAL,
                line_search_fn="strong_wolfe",tolerance_grad=1e-10,tolerance_change=1e-12)
            def closure():
                nonlocal calls
                calls+=1
                if calls>MAX_EVAL:raise ContractError("local rule fit budget")
                opt.zero_grad()
                loss=F.binary_cross_entropy_with_logits(x@w+b,y)+REG*(w.square().sum()+b.square())
                loss.backward();return loss
            opt.step(closure)
        w=w.detach().float();b=b.detach().float()
        logits=x.float()@w+b;correct=int(((logits>0).float()==truth.float()).sum())
        if not torch.isfinite(logits).all():raise ContractError("local rule nonfinite")
        rules[key]={"w":w.tolist(),"b":float(b)}
        reports[key]={"initial":initial,"closure_calls":calls,"examples":len(rows),
            "fit_correct":int(((logits>0).float()==y.float()).sum()),"true_correct":correct,
            "true_minimum_margin":float((logits*(2*truth.float()-1)).min())}
    return rules,reports

def materialize_rules(rules):
    """Fixed wiring only; all local decision coefficients come from fit."""
    if type(rules) is not dict or set(rules)!={"message","sum"}:raise ContractError("local learned rules")
    for key,width in (("message",2),("sum",1)):
        row=rules[key]
        if (type(row) is not dict or set(row)!={"w","b"} or type(row["w"]) is not list or len(row["w"])!=width
            or any(type(v) not in (float,int) or not math.isfinite(v) or abs(v)>100 for v in (*row["w"],row["b"]))):
            raise ContractError("local learned coefficient")
    t={k:torch.zeros(shape,dtype=torch.float32) for k,shape in SHAPES.items()}
    w=rules["message"]["w"];b=rules["message"]["b"];c=rules["sum"]["w"][0]
    for u in range(N):
        for v in range(N):
            i=N*u+v;t["message.w"][i,i]=w[0];t["message.w"][i,N*N+u]=w[1]
            t["sum.w"][v,i]=c
    t["message.b"].fill_(b)
    for v in range(N):
        t["sum.w"][v,N*N+v]=c
        t["query.w"][v,v]=w[0];t["query.w"][v,N+v]=w[1]
    t["sum.b"].fill_(rules["sum"]["b"]);t["query.b"].fill_(b);t["read.w"].fill_(1.)
    return t

def _validate_tensors(t):
    if set(t)!=set(SHAPES) or any(tuple(t[k].shape)!=s or t[k].dtype!=torch.float32 or not torch.isfinite(t[k]).all() for k,s in SHAPES.items()):
        raise ContractError("learned material tensors")

def stage(root,*,id,seed,mode,examples):
    identifier(id);root=Path(root).resolve()
    if root.exists():raise ContractError("learned artifact exists")
    rules,report=fit_rules(examples,seed=seed,mode=mode)
    t=materialize_rules(rules);_validate_tensors(t)
    root.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".learned-gates-",dir=root.parent))
    try:
        save_file(t,str(tmp/"weights.safetensors"))
        recipe={"algorithm":RULE,"origin":"TRAINED" if mode=="trained" else "CONTROL",
            "seed":seed,"mode":mode,"teacher_sha256":_hash(examples),"rules":rules,"fit":report,
            "optimizer":"LBFGS","max_iter":MAX_ITER,"max_eval":MAX_EVAL,"regularization":REG,
            "trainable_shared_coefficients":5,"vertices":N,"steps":STEPS,"torch_version":str(torch.__version__),
            "parents":[],"status":"EXPERIMENTAL_NOT_ADMITTED",
            "input_abi":"r1-padded-adjacency-source-target-mask-v1","output_abi":"binary-score-v1"}
        m={"contract":CONTRACT,"id":id,"recipe":recipe,"weights_sha256":digest(tmp/"weights.safetensors"),
            "file_bytes":(tmp/"weights.safetensors").stat().st_size,"weight_bytes":WEIGHT_BYTES,
            "shapes":{k:list(v) for k,v in SHAPES.items()}}
        sha=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":sha})
        check=LearnedReachability(tmp,expected_sha256=sha)
        if not all(torch.equal(check.t[k],v) for k,v in t.items()):raise ContractError("learned staging reload")
        tmp.rename(root);return sha
    finally:
        if tmp.exists():shutil.rmtree(tmp)

class LearnedReachability:
    """Fixed dense CPU threshold network, no fitting or teacher at load/forward."""
    def __init__(self,root,*,expected_sha256):
        self.root=Path(root).resolve()
        if not isinstance(expected_sha256,str) or not re.fullmatch("[0-9a-f]{64}",expected_sha256):
            raise ContractError("learned expected pin")
        try:
            path=self.root/"manifest.json"
            if path.stat().st_size>32768:raise ContractError("learned manifest bound")
            raw=json.loads(path.read_text(encoding="utf-8"));m=raw["manifest"];r=m["recipe"]
            if (set(raw)!={"manifest","sha256"} or set(m)!={"contract","id","recipe","weights_sha256","file_bytes","weight_bytes","shapes"}
                or raw["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256 or m["contract"]!=CONTRACT
                or m["weight_bytes"]!=WEIGHT_BYTES or m["shapes"]!={k:list(v) for k,v in SHAPES.items()}
                or r["algorithm"]!=RULE or r["mode"] not in MODES or r["seed"] not in SEEDS
                or r["vertices"]!=N or r["steps"]!=STEPS or r["status"]!="EXPERIMENTAL_NOT_ADMITTED"
                or r["torch_version"]!=str(torch.__version__)):
                raise ContractError("learned manifest identity")
            identifier(m["id"]);p=self.root/"weights.safetensors"
            if (type(m["file_bytes"]) is not int or not WEIGHT_BYTES<=m["file_bytes"]<=256*1024
                or p.stat().st_size!=m["file_bytes"] or digest(p)!=m["weights_sha256"]):
                raise ContractError("learned material identity")
            t=load_file(str(p),device="cpu");_validate_tensors(t)
            if digest(p)!=m["weights_sha256"]:raise ContractError("learned material changed")
        except (OSError,ValueError,TypeError,KeyError) as e:
            raise ContractError("learned artifact invalid") from e
        self.m=m;self.artifact_sha256=expected_sha256;self.t=t
        self._tensor_sha256={k:_hash(v.tolist()) for k,v in t.items()}
    def assert_live(self):
        if (digest(self.root/"weights.safetensors")!=self.m["weights_sha256"]
            or _hash(self.m)!=self.artifact_sha256
            or any(_hash(v.tolist())!=self._tensor_sha256[k] for k,v in self.t.items())):
            raise ContractError("learned live identity")
    @torch.inference_mode()
    def forward(self,x,*,steps=STEPS,return_state=False):
        if (type(return_state) is not bool or type(steps) is not int or not 1<=steps<=STEPS or not isinstance(x,torch.Tensor)
            or x.device.type!="cpu" or x.dtype!=torch.float32 or x.ndim!=2
            or not 1<=len(x)<=MAX_BATCH or x.shape[1]!=180 or not ((x==0)|(x==1)).all()):
            raise ContractError("learned neural input")
        a=x[:,:N*N];r=x[:,N*N:N*N+N];q=x[:,N*N+N:N*N+2*N];mask=x[:,N*N+2*N:]
        if (not (r.sum(1)==1).all() or not (q.sum(1)==1).all() or (r*q).any()
            or (r>mask).any() or (q>mask).any() or (a.reshape(-1,N,N)>mask[:,:,None]*mask[:,None,:]).any()):
            raise ContractError("learned input mask/query")
        def affine(key,z):return F.linear(z,self.t[key+".w"],self.t[key+".b"])
        def gate(key,z):return (affine(key,z)>0).float()
        for _ in range(steps):
            msg=gate("message",torch.cat((a,r),dim=1))
            r=gate("sum",torch.cat((msg,r),dim=1))*mask
        if return_state:
            if not torch.isfinite(r).all():raise ContractError("graph nonfinite latent state")
            return r
        score=affine("read",gate("query",torch.cat((r,q),dim=1))).squeeze(1)
        if not torch.isfinite(score).all():raise ContractError("learned nonfinite output")
        return score
    def predict(self,x,*,steps=STEPS):return [int(v>.5) for v in self.forward(x,steps=steps).tolist()]
    def workload(self,*,batch,steps=STEPS):
        if type(batch) is not int or not 1<=batch<=MAX_BATCH or type(steps) is not int or not 1<=steps<=STEPS:
            raise ContractError("learned work bound")
        return {"dense_multiply_accumulates":batch*(steps*(self.t["message.w"].numel()+self.t["sum.w"].numel())
            +self.t["query.w"].numel()+self.t["read.w"].numel()),"steps":steps,"weight_bytes":WEIGHT_BYTES,
            "scope":"explicit dense MAC count and owned weight payload; not peak or performance"}
