"""Teacher-assisted additive learning on an autonomously staged graph candidate.

Experimental new-family numerical transport (23), not live serial admission.
Reuse the existing generic pooled features and bounded readout fit. All
inherited weights stay exact; inference requires only the child's material.
"""
import json
import shutil
import tempfile
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import load_file,save_file

from .abi import ContractError
from .qwen3_fragments import _hash,_hex,_write
from .factory import digest
from .native_material_registry import _root,_path
from .managed_serial_application import _weight_cap
from .serial_reactivation_restore import _material_preflight
from .serial_local_variation import plan_variation,_context
from .serial_variation_qualification import read_candidate,_FrozenKernel
from .graph_full_reproduction import architecture,MAX_FILE,DIRECT,TRAINED
from .graph_acquired_competence import pooled_features,fit,SEEDS,MODES
from .reachability_weights import encode_input
from .reachability_protocol import decode,structural_signature
from .managed_serial_retention import _signature
from .social_serial import require

CONTRACT="serial-variation-acquired-readout-v1"
TAG=23
POOLING="active-mean-v1"
HEAD={"majority.w":(1,2),"majority.b":(1,)}


def _pin(t):
    return _hash({k:v.tolist() for k,v in sorted(t.items())})


def _teacher(rows,pin,excluded):
    require(type(rows) is list and len(rows)==48 and _hash(rows)==pin,
        "variation acquisition pinned teacher cohort")
    seen=set(excluded);x=[];y=[]
    for r in rows:
        require(type(r) is dict and set(r)=={"payload","expected"} and type(r["expected"]) is int
            and r["expected"] in (0,1),"variation acquisition teacher schema")
        sig=structural_signature(*decode(r["payload"])[:2])
        require(sig not in seen,"variation acquisition structural overlap")
        seen.add(sig);x.append(encode_input(r["payload"]));y.append(r["expected"])
    require(sum(y)==24,"variation acquisition balanced teacher")
    return torch.stack(x),y


class AcquiredVariation:
    """Independent teacher-off experimental inference material."""
    def __init__(self,root,*,expected_sha256,weight_budget_bytes):
        _hex(expected_sha256);self.root=_root(root)
        try:
            p=_path(self.root,"manifest.json");w=_path(self.root,"weights.safetensors")
            require(p.stat().st_size<=32768 and w.stat().st_size<=MAX_FILE,
                "variation acquisition material bound")
            raw=json.loads(p.read_text());m=raw["manifest"]
            shapes,n=architecture(m["architecture"]);all_shapes={**shapes,**HEAD}
            keys={"contract","tag","pooling","architecture","source_mode","candidate_sha256","candidate_weights_sha256",
                "plan_sha256","teacher_sha256","seed","mode","fit","inherited_sha256","weight_bytes",
                "shapes","weights_sha256","file_bytes","torch_version","status"}
            require(set(raw)=={"manifest","sha256"} and raw["sha256"]==expected_sha256==_hash(m)
                and set(m)==keys and m["contract"]==CONTRACT and m["tag"]==TAG and m["pooling"]==POOLING
                and m["source_mode"] in ("clone","mutation") and m["seed"] in SEEDS and m["mode"] in MODES
                and m["status"]=="EXPERIMENTAL_NOT_ADMITTED" and m["torch_version"]==str(torch.__version__)
                and m["weight_bytes"]==n+12<=_weight_cap(weight_budget_bytes)
                and m["shapes"]=={k:list(v) for k,v in all_shapes.items()}
                and n+12<=m["file_bytes"]==w.stat().st_size and digest(w)==m["weights_sha256"],
                "variation acquisition material identity/cap")
            for k in ("candidate_sha256","candidate_weights_sha256","plan_sha256","teacher_sha256","inherited_sha256","weights_sha256"):
                _hex(m[k])
            t=load_file(str(w),device="cpu")
            require(set(t)==set(all_shapes) and all(tuple(t[k].shape)==v and t[k].dtype==torch.float32
                and torch.isfinite(t[k]).all() for k,v in all_shapes.items())
                and _pin({k:t[k] for k in shapes})==m["inherited_sha256"] and digest(w)==m["weights_sha256"],
                "variation acquisition exact independent tensors")
        except ContractError:raise
        except (OSError,ValueError,TypeError,KeyError) as e:
            raise ContractError("variation acquisition material schema") from e
        self.t=t;self.m=m;self.sha=expected_sha256;self._tensor_pin=_pin(t)

    def assert_live(self):
        require(_hash(self.m)==self.sha and _pin(self.t)==self._tensor_pin
            and digest(self.root/"weights.safetensors")==self.m["weights_sha256"],"variation acquisition live identity")

    @torch.inference_mode()
    def state(self,payload):
        self.assert_live();x=encode_input(payload)[None,:]
        return _FrozenKernel(self.t,self.m["architecture"]).forward(x)

    @torch.inference_mode()
    def predict(self,payload):
        require(type(payload) in (tuple,list) and 2<=len(payload)<=128
            and all(type(v) is int and 0<=v<=1000000 for v in payload),"variation acquisition numeric ABI")
        if payload[0]!=TAG:return None
        self.assert_live();x=encode_input(payload[1:])[None,:]
        state=_FrozenKernel(self.t,self.m["architecture"]).forward(x)
        score=F.linear(pooled_features(state,x,pooling=POOLING),self.t["majority.w"],self.t["majority.b"]).item()
        return int(score>0)


@torch.inference_mode(False)
@torch.enable_grad()
def stage_acquisition(host,plan,material_root,candidate_root,candidate_pin,source_mode,teacher,output,*,
                      teacher_sha256,excluded,seed,mode,source_weight_cap,child_weight_cap):
    """Prepare a separate complete child; no live state or admission changes."""
    require(seed in SEEDS and mode in MODES and source_mode in ("clone","mutation"),
        "variation acquisition control")
    actual=plan_variation(host,plan["session"],plan["checkpoint"],authorization_sha256=plan["authorization_sha256"],
        seed=plan["seed"],max_births=plan["max_births"])
    require(actual==plan and len(plan["chosen"])==1,"variation acquisition exact local plan")
    req=next(q for q in plan["requests"] if q["id"]==plan["chosen"][0]);row=req["parent"]
    _,_,boundary,materials=_context(host,plan["session"],plan["checkpoint"],plan["authorization_sha256"])
    require(row["bytes"]+12<=_weight_cap(child_weight_cap),"variation acquisition child cap")
    root=_root(material_root);_material_preflight(root,materials,source_weight_cap)
    seen=set(excluded)
    for raw, in host.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(plan["session"],)):
        sig=_signature(json.loads(raw)["payload"])
        if sig is not None:seen.add(sig)
    x,y=_teacher(teacher,teacher_sha256,seen)
    out=Path(output).absolute();require(not out.exists() and not out.is_symlink(),"variation acquisition output exists")
    p=_path(root,row["root"]);m=json.loads((p/"manifest.json").read_text())["manifest"]
    kind=m["contract"];shapes,size=architecture(kind);w=p/"weights.safetensors";parentpin=digest(w)
    parent=load_file(str(w),device="cpu")
    tensors,manifest=read_candidate(_path(_root(candidate_root),source_mode),req,plan,candidate_pin,
        source_mode,parent,kind,parentpin)
    inherited=_pin(tensors)
    with torch.no_grad():
        state=_FrozenKernel(tensors,kind).forward(x)
        features=pooled_features(state,x,pooling=POOLING)
    head,training=fit(features,y,seed=seed,mode=mode)
    t={**{k:v.clone() for k,v in tensors.items()},**head}
    require(_pin({k:t[k] for k in shapes})==inherited and all(t[k].data_ptr()!=tensors[k].data_ptr() for k in shapes),
        "variation acquisition inherited weights")
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".serial-acquisition-",dir=out.parent))
    try:
        weights=tmp/"weights.safetensors";save_file(t,str(weights))
        m={"contract":CONTRACT,"tag":TAG,"pooling":POOLING,"architecture":kind,"source_mode":source_mode,
            "candidate_sha256":candidate_pin,"candidate_weights_sha256":manifest["weights_sha256"],
            "plan_sha256":_hash(plan),"teacher_sha256":teacher_sha256,"seed":seed,"mode":mode,"fit":training,
            "inherited_sha256":inherited,"weight_bytes":size+12,"shapes":{k:list(v) for k,v in {**shapes,**HEAD}.items()},
            "weights_sha256":digest(weights),"file_bytes":weights.stat().st_size,"torch_version":str(torch.__version__),
            "status":"EXPERIMENTAL_NOT_ADMITTED"}
        pin=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":pin})
        child=AcquiredVariation(tmp,expected_sha256=pin,weight_budget_bytes=child_weight_cap)
        require(all(torch.equal(child.t[k],v) and child.t[k].data_ptr()!=v.data_ptr() for k,v in t.items()),
            "variation acquisition reload")
        require(digest(w)==parentpin and _pin(tensors)==inherited and
            _context(host,plan["session"],plan["checkpoint"],plan["authorization_sha256"])[2]==boundary,
            "variation acquisition source changed")
        require(not out.exists(),"variation acquisition output exists");tmp.rename(out);return pin
    finally:
        if tmp.exists():shutil.rmtree(tmp)
