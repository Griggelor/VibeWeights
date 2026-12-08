"""Experimental independent temporal readout acquisition.

An ordinary shared recurrent neural readout receives query-conditioned
numeric latent states. No explicit distance, parity, traversal or teacher
is used during inference. Parent recurrence tensors are copied, not fitted.
"""
import json,math
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from .qwen3_fragments import _hash,_hex,_write
from .factory import digest
from .graph_full_reproduction import architecture,MAX_FILE
from .reachability_weights import N,STEPS
from .serial_graph_latent_trace import trace
from .serial_variation_acquisition import _pin
from .social_serial import require

CONTRACT="serial-temporal-readout-candidate-v1"
SEEDS=(227001,227002,227003)
MODES=("trained","initial","reversed","terminal")
WIDTH=8
STEPS_FIT=512
TAG=26
HEAD={"cell.in":(WIDTH,1),"cell.rec":(WIDTH,WIDTH),"cell.b":(WIDTH,),
      "out.w":(1,WIDTH),"out.b":(1,)}
HEAD_BYTES=4*sum(math.prod(v) for v in HEAD.values())
MAX_BYTES=256*1024

def logits(states,query,t,*,terminal=False):
    require(states.ndim==3 and states.shape[1:]==(STEPS,N)
            and query.shape==(len(states),N),"temporal readout state shape")
    # Standard query-conditioned projection; neither first-arrival time nor
    # a hard-coded alternating/transition rule is an input feature.
    values=(states*query.unsqueeze(1)).sum(dim=-1,keepdim=True)
    if terminal:values=values[:,-1:].expand(-1,STEPS,-1)
    h=torch.zeros((len(states),WIDTH),dtype=states.dtype,device=states.device)
    for step in range(STEPS):
        h=torch.tanh(F.linear(values[:,step],t["cell.in"],t["cell.b"])+F.linear(h,t["cell.rec"]))
    return F.linear(h,t["out.w"],t["out.b"]).flatten()

def initial(seed):
    require(seed in SEEDS,"temporal readout fixed seed")
    rng=torch.Generator().manual_seed(seed)
    return {k:torch.randn(v,generator=rng,dtype=torch.float32)*.25 for k,v in HEAD.items()}

@torch.inference_mode(False)
@torch.enable_grad()
def fit(states,query,labels,*,seed,mode):
    require(mode in MODES and seed in SEEDS and states.shape==(48,STEPS,N)
            and query.shape==(48,N) and states.dtype==query.dtype==torch.float32
            and states.device.type==query.device.type=="cpu"
            and torch.isfinite(states).all() and torch.isfinite(query).all()
            and type(labels) is list and len(labels)==48
            and all(type(y) is int and y in (0,1) for y in labels) and sum(labels)==24,
            "temporal readout exact teacher")
    # Clone outside inference tensor storage before autograd.
    s=states.detach().clone();q=query.detach().clone()
    t={k:torch.nn.Parameter(v) for k,v in initial(seed).items()}
    before=_pin({k:v.detach() for k,v in t.items()})
    y=torch.tensor(labels,dtype=torch.float32);target=1-y if mode=="reversed" else y
    terminal=mode=="terminal";steps=0
    if mode!="initial":
        opt=torch.optim.Adam(list(t.values()),lr=.015)
        for _ in range(STEPS_FIT):
            opt.zero_grad()
            score=logits(s,q,t,terminal=terminal)
            loss=F.binary_cross_entropy_with_logits(score,target)
            require(torch.isfinite(loss),"temporal readout finite loss")
            loss.backward();torch.nn.utils.clip_grad_norm_(list(t.values()),5.)
            opt.step();steps+=1
    material={k:v.detach().clone() for k,v in t.items()}
    require(all(torch.isfinite(v).all() for v in material.values()),"temporal readout finite material")
    with torch.no_grad():
        score=logits(s,q,material,terminal=terminal);pred=(score>0).long()
        metrics={"initial_sha256":before,"final_sha256":_pin(material),"steps":steps,
                 "teacher_correct":int((pred==y.long()).sum()),
                 "fit_label_correct":int((pred==target.long()).sum()),
                 "teacher_loss":float(F.binary_cross_entropy_with_logits(score,y))}
    return material,metrics

def native_trace(tensors,kind,raw):
    return trace(tensors,kind,raw,expected_tensors_sha256=_pin(tensors),
                 horizons=list(range(1,STEPS+1)),forward_limit=STEPS,
                 state_byte_limit=4*len(raw)*N*(STEPS+2))

class TemporalCandidate:
    def __init__(self,root,*,expected_sha256):
        _hex(expected_sha256);self.root=Path(root)
        p=self.root/"manifest.json";w=self.root/"weights.safetensors"
        require(p.is_file() and w.is_file() and p.stat().st_size<=65536 and w.stat().st_size<=MAX_FILE,
                "temporal candidate artifact bounds")
        raw=json.loads(p.read_text());m=raw["manifest"]
        shapes,size=architecture(m["architecture"]);all_shapes={**shapes,**HEAD}
        require(set(raw)=={"manifest","sha256"} and raw["sha256"]==expected_sha256==_hash(m)
                and m["contract"]==CONTRACT and m["status"]=="EXPERIMENTAL_NOT_ADMITTED"
                and m["mode"] in MODES and m["seed"] in SEEDS and m["tag"]==TAG
                and m["torch_version"]==str(torch.__version__)
                and m["weight_bytes"]==size+HEAD_BYTES<=MAX_BYTES
                and m["shapes"]=={k:list(v) for k,v in all_shapes.items()}
                and m["weight_bytes"]<=w.stat().st_size==m["file_bytes"]
                and digest(w)==m["weights_sha256"],"temporal candidate manifest")
        t=load_file(str(w),device="cpu")
        require(set(t)==set(all_shapes) and all(tuple(t[k].shape)==v and t[k].dtype==torch.float32
                    and torch.isfinite(t[k]).all() for k,v in all_shapes.items())
                and _pin({k:t[k] for k in shapes})==m["recurrence_sha256"]
                and _pin({k:t[k] for k in HEAD})==m["fit"]["final_sha256"],
                "temporal candidate exact tensor coverage")
        self.m=m;self.sha=expected_sha256;self.t=t;self.pin=_pin(t)
    def assert_live(self):
        require(_hash(self.m)==self.sha and _pin(self.t)==self.pin
                and digest(self.root/"weights.safetensors")==self.m["weights_sha256"],
                "temporal candidate immutable live")
    @torch.inference_mode()
    def evaluate_raw(self,raw):
        self.assert_live();shapes,_=architecture(self.m["architecture"])
        rec=native_trace({k:self.t[k] for k in shapes},self.m["architecture"],raw)
        s=torch.tensor(rec["states"],dtype=torch.float32);q=torch.tensor(rec["query"],dtype=torch.float32)
        score=logits(s,q,self.t,terminal=self.m["mode"]=="terminal")
        require(torch.isfinite(score).all(),"temporal candidate finite output")
        return {"predictions":(score>0).long().tolist(),"scores":score.tolist(),
                "native_batch_forwards":rec["native_batch_forwards"]}
    def predict(self,payload):
        if type(payload) not in (tuple,list) or not payload or payload[0]!=TAG:return None
        return self.evaluate_raw([list(payload[1:])])["predictions"][0]

def stage(tensors,kind,teacher_rows,output,*,source_pin,teacher_pin,authority_pin):
    """Teacher-only candidates and selection. No held/diagnostic argument."""
    for p in (source_pin,teacher_pin,authority_pin):_hex(p)
    require(_hash(teacher_rows)==teacher_pin and len(teacher_rows)==48
            and all(r["payload"][0]==TAG for r in teacher_rows),"temporal exact teacher rows")
    shapes,size=architecture(kind);parent=_pin(tensors)
    require(set(tensors)==set(shapes) and size+HEAD_BYTES<=MAX_BYTES,"temporal parent material")
    rec=native_trace(tensors,kind,[r["payload"][1:] for r in teacher_rows])
    s=torch.tensor(rec["states"],dtype=torch.float32);q=torch.tensor(rec["query"],dtype=torch.float32)
    y=[r["expected"] for r in teacher_rows];out=Path(output);out.mkdir(parents=True,exist_ok=False)
    candidates={}
    for seed in SEEDS:
        for mode in MODES:
            head,metrics=fit(s,q,y,seed=seed,mode=mode)
            t={**{k:v.detach().clone() for k,v in tensors.items()},**head}
            require(all(t[k].data_ptr()!=tensors[k].data_ptr() for k in shapes)
                    and _pin({k:t[k] for k in shapes})==parent,"temporal independent full recurrence")
            name=f"{seed}-{mode}";path=out/name;path.mkdir()
            w=path/"weights.safetensors";save_file(t,str(w))
            m={"contract":CONTRACT,"status":"EXPERIMENTAL_NOT_ADMITTED","tag":TAG,"architecture":kind,
               "source_sha256":source_pin,"recurrence_sha256":parent,"teacher_sha256":teacher_pin,
               "authority_sha256":authority_pin,"seed":seed,"mode":mode,"fit":metrics,
               "weight_bytes":size+HEAD_BYTES,"weights_sha256":digest(w),"file_bytes":w.stat().st_size,
               "shapes":{k:list(v.shape) for k,v in t.items()},"torch_version":str(torch.__version__)}
            pin=_hash(m);_write(path/"manifest.json",{"manifest":m,"sha256":pin})
            child=TemporalCandidate(path,expected_sha256=pin)
            require(all(torch.equal(child.t[k],v) and child.t[k].data_ptr()!=v.data_ptr() for k,v in t.items()),
                    "temporal independent reload")
            candidates[name]={"sha256":pin,"fit":metrics,"mode":mode,"seed":seed,"weight_bytes":m["weight_bytes"]}
    require(_pin(tensors)==parent,"temporal parent unchanged")
    trained=[k for k,v in candidates.items() if v["mode"]=="trained"]
    selected=min(trained,key=lambda k:(-candidates[k]["fit"]["teacher_correct"],candidates[k]["fit"]["teacher_loss"],k))
    return {"candidates":candidates,"selected":selected,"source_sha256":source_pin,
            "recurrence_sha256":parent,"teacher_sha256":teacher_pin,"authority_sha256":authority_pin,
            "teacher_trace_sha256":_hash(rec),"selection":"teacher-correct-then-loss-then-id-v1",
            "held_used":False,"admission_authorized":False}
