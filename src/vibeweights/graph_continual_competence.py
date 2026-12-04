"""Second additive competence generation; full independent material.

The second readout reuses a supplied generic normalized representation.
No graph oracle, threshold formula, or parent material is used in inference.
"""
import json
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
from .graph_acquired_competence import (AcquiredGraph,ALL_SHAPES,BYTES,SEEDS,MODES,
    NORMALIZED_CONTRACT,pooled_features,fit)
from .reachability_learned_gates import LearnedReachability
from .reachability_weights import STEPS

CONTRACT="graph-continual-two-acquisitions-v1"
POOLING="active-mean-v1"
SHAPES={**ALL_SHAPES,"second.w":(1,2),"second.b":(1,)}
WEIGHT_BYTES=BYTES+12


def require(ok,why):
    if not ok:raise ContractError(why)


def retained_sha(t):
    return _hash({k:t[k].tolist() for k in sorted(ALL_SHAPES)})


def stage(root,parent,*,id,seed,mode,teacher_x,teacher_y,teacher_sha256):
    identifier(id);_hex(teacher_sha256)
    require(type(parent) is AcquiredGraph and parent.m["contract"]==NORMALIZED_CONTRACT and
        parent.pooling==POOLING and parent.m["mode"]=="trained" and parent.m["seed"]==seed,
        "continual trained first generation")
    parent.assert_live()
    state=LearnedReachability.forward(parent,teacher_x,return_state=True)
    new,report=fit(pooled_features(state,teacher_x,pooling=POOLING),teacher_y,seed=seed,mode=mode)
    t={**{k:v.clone() for k,v in parent.t.items()},
       "second.w":new["majority.w"],"second.b":new["majority.b"]}
    retained=retained_sha(parent.t)
    require(retained_sha(t)==retained,"continual retained tensor pin")
    root=Path(root).resolve();require(not root.exists(),"continual output exists")
    root.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".graph-continual-",dir=root.parent))
    try:
        save_file(t,str(tmp/"weights.safetensors"))
        m={"contract":CONTRACT,"id":id,"generation":2,"pooling":POOLING,"seed":seed,"mode":mode,
            "parent_sha256":parent.artifact_sha256,"parent_weights_sha256":parent.m["weights_sha256"],
            "ancestor_sha256":parent.m["parent_sha256"],"first_teacher_sha256":parent.m["teacher_sha256"],
            "teacher_sha256":teacher_sha256,"retained_sha256":retained,"fit":report,
            "weight_bytes":WEIGHT_BYTES,"weights_sha256":digest(tmp/"weights.safetensors"),
            "file_bytes":(tmp/"weights.safetensors").stat().st_size,
            "shapes":{k:list(v) for k,v in SHAPES.items()},"torch_version":str(torch.__version__)}
        sha=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":sha})
        check=ContinualGraph(tmp,expected_sha256=sha)
        require(all(torch.equal(t[k],check.t[k]) for k in t),"continual material reload")
        parent.assert_live();tmp.rename(root);return sha
    finally:
        if tmp.exists():shutil.rmtree(tmp)


class ContinualGraph(AcquiredGraph):
    def __init__(self,root,*,expected_sha256):
        self.root=Path(root).resolve();_hex(expected_sha256)
        try:
            p=self.root/"manifest.json"
            require(p.stat().st_size<=32768,"continual manifest size")
            raw=json.loads(p.read_text(encoding="utf-8"));m=raw["manifest"]
            require(set(raw)=={"manifest","sha256"} and raw["sha256"]==expected_sha256 and
                _hash(m)==expected_sha256 and set(m)=={"contract","id","generation","pooling","seed","mode",
                    "parent_sha256","parent_weights_sha256","ancestor_sha256","first_teacher_sha256",
                    "teacher_sha256","retained_sha256","fit","weight_bytes","weights_sha256","file_bytes",
                    "shapes","torch_version"} and m["contract"]==CONTRACT and m["generation"]==2 and
                m["pooling"]==POOLING and m["seed"] in SEEDS and m["mode"] in MODES and
                m["torch_version"]==str(torch.__version__) and m["weight_bytes"]==WEIGHT_BYTES and
                m["shapes"]=={k:list(v) for k,v in SHAPES.items()},"continual artifact identity")
            identifier(m["id"])
            for k in ("parent_sha256","parent_weights_sha256","ancestor_sha256","first_teacher_sha256",
                      "teacher_sha256","retained_sha256","weights_sha256"):_hex(m[k])
            p=self.root/"weights.safetensors"
            require(WEIGHT_BYTES<=m["file_bytes"]<=256*1024 and p.stat().st_size==m["file_bytes"] and
                digest(p)==m["weights_sha256"],"continual material pin")
            t=load_file(str(p),device="cpu")
            require(set(t)==set(SHAPES) and all(tuple(v.shape)==SHAPES[k] and v.dtype==torch.float32 and
                bool(torch.isfinite(v).all()) for k,v in t.items()),"continual tensor schema")
            require(retained_sha(t)==m["retained_sha256"] and digest(p)==m["weights_sha256"],
                "continual retained material pin")
        except (OSError,ValueError,TypeError,KeyError) as e:
            raise ContractError("continual artifact") from e
        self.t=t;self.m=m;self.pooling=POOLING;self.artifact_sha256=expected_sha256
        self._tensor_sha={k:_hash(v.tolist()) for k,v in t.items()}

    @torch.inference_mode()
    def forward(self,x,*,task="reachability",steps=STEPS):
        if task!="second":return super().forward(x,task=task,steps=steps)
        state=LearnedReachability.forward(self,x,steps=steps,return_state=True)
        return F.linear(pooled_features(state,x,pooling=self.pooling),self.t["second.w"],self.t["second.b"]).flatten()
