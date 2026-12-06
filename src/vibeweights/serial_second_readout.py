"""Independent experimental descendant with a generic multiplicative readout.

Every inherited tensor is owned by the child. New coefficients are fitted
from bounded graph teacher examples; inference has no teacher, traversal,
parity formula, parent fallback or graph-task router. No live admission.
"""
import json,shutil,tempfile,math
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from .qwen3_fragments import _hash,_hex,_write
from .factory import digest
from .native_material_registry import _root,_path
from .managed_serial_application import _weight_cap
from .graph_full_reproduction import architecture,MAX_FILE
from .reachability_weights import N,encode_input
from .serial_variation_acquisition import AcquiredVariation,HEAD as INHERITED_HEAD,_pin
from .serial_variation_qualification import _FrozenKernel
from .serial_local_variation import _stage_tensor_set
from .full_expert_mutation import rms,RATE
from .graph_acquired_competence import pooled_features
from .social_serial import require

CONTRACT="serial-second-skill-multiplicative-readout-v1"
TAG=24
CHANNELS=4
HEAD={"factor.w":(CHANNELS,1),"factor.b":(CHANNELS,),
      "decision.w":(1,CHANNELS),"decision.b":(1,)}
ADDED_BYTES=4*sum(math.prod(s) for s in HEAD.values())
SEEDS=(214001,214002,214003)
SOURCES=("clone","mutation")
MODES=("trained","initial","reversed")
STEPS=768
MAX_BATCH=128
MAX_CHILD_BYTES=256*1024


def _features(state,x,t):
    # Shared learnable affine factor per latent coordinate. Product pooling
    # is a generic permutation invariant nonlinear aggregation. Padded
    # coordinates are neutral; no graph size/answer shortcut or parity op.
    require(state.shape==(len(x),N) and x.shape==(len(x),180) and torch.isfinite(state).all(),
            "second readout native state shape")
    factors=F.linear(state.unsqueeze(-1),t["factor.w"],t["factor.b"])
    mask=x[:,-N:].unsqueeze(-1).bool()
    return torch.where(mask,factors,torch.ones_like(factors)).prod(dim=1)


def logits(state,x,t):
    return F.linear(_features(state,x,t),t["decision.w"],t["decision.b"]).flatten()


def fit(state,x,labels,*,seed,mode):
    require(seed in SEEDS and mode in MODES and state.shape==(48,N) and x.shape==(48,180)
            and state.dtype==x.dtype==torch.float32 and state.device.type==x.device.type=="cpu"
            and torch.isfinite(state).all() and type(labels) is list and len(labels)==48
            and all(type(y) is int and y in (0,1) for y in labels) and sum(labels)==24,
            "second readout exact bounded teacher")
    rng=torch.Generator().manual_seed(seed)
    # Symmetric random signs and near-unit magnitudes for both endpoints,
    # independent of labels. No analytic alternating coefficients.
    endpoints=(2*torch.randint(0,2,(CHANNELS,2),generator=rng,dtype=torch.int64)-1).double()
    endpoints*=.8+.4*torch.rand((CHANNELS,2),generator=rng,dtype=torch.float64)
    t={"factor.w":torch.nn.Parameter((endpoints[:,1]-endpoints[:,0]).unsqueeze(1)),
       "factor.b":torch.nn.Parameter(endpoints[:,0].clone()),
       "decision.w":torch.nn.Parameter(torch.randn((1,CHANNELS),generator=rng,dtype=torch.float64)*.1),
       "decision.b":torch.nn.Parameter(torch.randn((1,),generator=rng,dtype=torch.float64)*.1)}
    initial=_pin({k:v.detach().float() for k,v in t.items()})
    y=torch.tensor(labels,dtype=torch.float64)
    target=1-y if mode=="reversed" else y
    calls=0
    if mode!="initial":
        opt=torch.optim.Adam(list(t.values()),lr=.015)
        for _ in range(STEPS):
            opt.zero_grad()
            score=logits(state.double(),x.double(),t)
            loss=F.binary_cross_entropy_with_logits(score,target)+.0001*sum(v.square().sum() for v in t.values())
            require(torch.isfinite(loss),"second readout finite loss")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(t.values()),5.)
            opt.step();calls+=1
            with torch.no_grad():
                for v in t.values():v.clamp_(-8.,8.)
    material={k:v.detach().float() for k,v in t.items()}
    require(all(torch.isfinite(v).all() for v in material.values()),"second readout finite weights")
    pred=(logits(state,x,material)>0).long()
    return material,{"initial_sha256":initial,"final_sha256":_pin(material),"steps":calls,
        "teacher_examples":48,"teacher_correct":int((pred==y.long()).sum()),
        "fit_label_correct":int((pred==target.long()).sum())}


class SecondSkillCandidate:
    """Source-free CPU inference from exact independent safetensors."""
    def __init__(self,root,*,expected_sha256,weight_budget_bytes):
        self.root=_root(root);_hex(expected_sha256)
        p=_path(self.root,"manifest.json");w=_path(self.root,"weights.safetensors")
        require(p.stat().st_size<=65536 and w.stat().st_size<=MAX_FILE,"second readout file bounds")
        raw=json.loads(p.read_text());m=raw["manifest"]
        shapes,size=architecture(m["architecture"]);all_shapes={**shapes,**INHERITED_HEAD,**HEAD}
        keys={"contract","status","tag","architecture","source_mode","mode","seed","parent_sha256",
              "parent_weights_sha256","parent_tensor_sha256","inherited_sha256","variation","authority_sha256",
              "perception_revision_sha256","teacher_sha256","fit","weight_bytes","weights_sha256","file_bytes",
              "shapes","torch_version"}
        require(set(raw)=={"manifest","sha256"} and raw["sha256"]==expected_sha256==_hash(m)
                and set(m)==keys and m["contract"]==CONTRACT and m["status"]=="EXPERIMENTAL_NOT_ADMITTED"
                and m["tag"]==TAG and m["source_mode"] in SOURCES and m["mode"] in MODES and m["seed"] in SEEDS
                and m["torch_version"]==str(torch.__version__)
                and m["weight_bytes"]==size+12+ADDED_BYTES<=_weight_cap(weight_budget_bytes)
                and m["shapes"]=={k:list(v) for k,v in all_shapes.items()}
                and m["weight_bytes"]<=m["file_bytes"]==w.stat().st_size and digest(w)==m["weights_sha256"],
                "second readout exact independent material")
        for k in ("parent_sha256","parent_weights_sha256","parent_tensor_sha256","inherited_sha256",
                  "authority_sha256","perception_revision_sha256","teacher_sha256","weights_sha256"):_hex(m[k])
        t=load_file(str(w),device="cpu")
        require(set(t)==set(all_shapes) and all(tuple(t[k].shape)==v and t[k].dtype==torch.float32
                and torch.isfinite(t[k]).all() for k,v in all_shapes.items())
                and _pin({k:t[k] for k in (*shapes,*INHERITED_HEAD)})==m["inherited_sha256"]
                and _pin({k:t[k] for k in HEAD})==m["fit"]["final_sha256"] and digest(w)==m["weights_sha256"],
                "second readout exact tensor coverage")
        self.t=t;self.m=m;self.sha=expected_sha256;self._tensor_pin=_pin(t)

    def assert_live(self):
        require(_hash(self.m)==self.sha and _pin(self.t)==self._tensor_pin and
                digest(self.root/"weights.safetensors")==self.m["weights_sha256"],"second readout live material")

    @torch.inference_mode()
    def evaluate_raw(self,payloads):
        self.assert_live()
        require(type(payloads) is list and 1<=len(payloads)<=MAX_BATCH,"second readout bounded native batch")
        x=torch.stack([encode_input(p) for p in payloads])
        shapes,_=architecture(self.m["architecture"])
        state=_FrozenKernel({k:self.t[k] for k in shapes},self.m["architecture"]).forward(x)
        score=logits(state,x,self.t)
        majority=F.linear(pooled_features(state,x,pooling="active-mean-v1"),
                          self.t["majority.w"],self.t["majority.b"]).flatten()
        require(torch.isfinite(score).all() and torch.isfinite(majority).all(),"second readout finite native output")
        return {"states":state.tolist(),"predictions":(score>0).long().tolist(),
                "majority":(majority>0).long().tolist(),"scores":score.tolist()}

    def predict(self,payload):
        if type(payload) not in (list,tuple) or not payload or payload[0]!=TAG:return None
        return self.evaluate_raw([list(payload[1:])])["predictions"][0]


@torch.inference_mode(False)
@torch.enable_grad()
def stage(parent,output,teacher_rows,*,teacher_sha256,perception_revision_sha256,
          authority_sha256,source_mode,seed,mode,weight_budget_bytes):
    require(type(parent) is AcquiredVariation and source_mode in SOURCES and seed in SEEDS and mode in MODES,
            "second readout exact parent/control")
    _hex(perception_revision_sha256);_hex(authority_sha256);_hex(teacher_sha256)
    require(type(teacher_rows) is list and len(teacher_rows)==48 and _hash(teacher_rows)==teacher_sha256,
            "second readout exact teacher pin")
    parent.assert_live();parent_pin=_pin(parent.t)
    shapes,size=architecture(parent.m["architecture"])
    require(size+12+ADDED_BYTES<=_weight_cap(weight_budget_bytes),"second readout owned child cap")
    original={k:parent.t[k] for k in shapes}
    t,variation=_stage_tensor_set(original,shapes,seed,0. if source_mode=="clone" else RATE,rms(original["message.w"]) or 1.)
    t.update({k:parent.t[k].clone() for k in INHERITED_HEAD})
    require(all(t[k].data_ptr()!=parent.t[k].data_ptr() for k in t)
            and all(torch.equal(t[k],parent.t[k]) for k in INHERITED_HEAD),"second readout independent inherited tensors")
    inherited=_pin(t)
    x=torch.stack([encode_input(r["payload"][1:]) for r in teacher_rows]);y=[r["expected"] for r in teacher_rows]
    with torch.no_grad():
        state=_FrozenKernel({k:t[k] for k in shapes},parent.m["architecture"]).forward(x)
        parent_state=_FrozenKernel(original,parent.m["architecture"]).forward(x)
    head,report=fit(state,x,y,seed=seed,mode=mode)
    report["teacher_state_retained"]=int((state==parent_state).all(dim=1).sum())
    t.update(head)
    out=Path(output).absolute();require(not out.exists() and not out.is_symlink(),"second readout output exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".second-readout-",dir=out.parent))
    try:
        w=tmp/"weights.safetensors";save_file(t,str(w))
        m={"contract":CONTRACT,"status":"EXPERIMENTAL_NOT_ADMITTED","tag":TAG,"architecture":parent.m["architecture"],
           "source_mode":source_mode,"mode":mode,"seed":seed,"parent_sha256":parent.sha,
           "parent_weights_sha256":parent.m["weights_sha256"],"parent_tensor_sha256":parent_pin,
           "inherited_sha256":inherited,"variation":variation,"authority_sha256":authority_sha256,
           "perception_revision_sha256":perception_revision_sha256,"teacher_sha256":teacher_sha256,"fit":report,
           "weight_bytes":size+12+ADDED_BYTES,"weights_sha256":digest(w),"file_bytes":w.stat().st_size,
           "shapes":{k:list(v.shape) for k,v in t.items()},"torch_version":str(torch.__version__)}
        pin=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":pin})
        child=SecondSkillCandidate(tmp,expected_sha256=pin,weight_budget_bytes=weight_budget_bytes)
        require(all(torch.equal(child.t[k],v) and child.t[k].data_ptr()!=v.data_ptr() for k,v in t.items()),
                "second readout exact material reload")
        parent.assert_live();require(_pin(parent.t)==parent_pin,"second readout parent unchanged")
        tmp.rename(out);return {"sha256":pin,"manifest":m}
    finally:
        if tmp.exists():shutil.rmtree(tmp)
