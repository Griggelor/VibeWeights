"""Full independent graph weight reproduction, not a competence admission gate.

Only complete native FP32 tensors are copied/mutated. The inherited fixed
execution architecture is retained; no teacher, refitting, adapter or parent
material access during inference. Parent journal evidence is checked on
explicit additive admission, not inferred from a filename.
"""
import json
import math
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .qwen3_fragments import _hash,_hex,_write
from .reachability_weights import ReachabilityWeights,SHAPES as DIRECT_SHAPES,WEIGHT_BYTES as DIRECT_BYTES
from .reachability_learned_gates import LearnedReachability,SHAPES as TRAINED_SHAPES,WEIGHT_BYTES as TRAINED_BYTES
from .full_expert_mutation import mutate_tensor,rms,_seed,RATE
from .experience_boundary import experience_boundary
from .social_selection import _source
from . import social_revisions

CONTRACT="graph-full-reproduction-v1"
DIRECT="direct-recurrent-reachability-v1"
TRAINED="trained-recurrent-local-gates-v1"
STATUS="EXPERIMENTAL_UNKNOWN_COMPETENCE"
MAX_MANIFEST=32768
MAX_FILE=256*1024

def architecture(kind):
    if kind==DIRECT:return DIRECT_SHAPES,DIRECT_BYTES
    if kind==TRAINED:return TRAINED_SHAPES,TRAINED_BYTES
    raise ContractError("graph reproduction architecture")

def _validate(m):
    if (type(m) is not dict or set(m)!={"contract","id","architecture","count","status","seed","rate",
          "zero_scale","parent","weights_sha256","file_bytes","weight_bytes","shapes","metrics","torch_version"}
        or m["contract"]!=CONTRACT or m["status"]!=STATUS or m["torch_version"]!=str(torch.__version__)
        or type(m["count"]) is not int or not 3<=m["count"]<=8
        or type(m["seed"]) is not int or not 0<=m["seed"]<2**63
        or type(m["rate"]) not in (int,float) or m["rate"] not in (0.,RATE)
        or type(m["zero_scale"]) not in (int,float) or not math.isfinite(m["zero_scale"]) or m["zero_scale"]<=0):
        raise ContractError("graph reproduction manifest")
    identifier(m["id"]);_hex(m["weights_sha256"]);shapes,size=architecture(m["architecture"])
    if (m["shapes"]!={k:list(v) for k,v in shapes.items()} or m["weight_bytes"]!=size
        or type(m["file_bytes"]) is not int or not size<=m["file_bytes"]<=MAX_FILE
        or type(m["metrics"]) is not dict or set(m["metrics"])!=set(shapes)):
        raise ContractError("graph reproduction coverage")
    for k,v in m["metrics"].items():
        if (type(v) is not dict or set(v)!={"elements","changed","parent_rms","reference_rms","relative_delta"}
            or type(v["elements"]) is not int or v["elements"]!=math.prod(shapes[k])
            or type(v["changed"]) is not int or not 0<=v["changed"]<=v["elements"]
            or any(type(v[x]) not in (int,float) or not math.isfinite(v[x]) or v[x]<0 for x in ("parent_rms","reference_rms","relative_delta"))
            or v["reference_rms"]!=(v["parent_rms"] or m["zero_scale"])
            or abs(v["relative_delta"]-m["rate"])>1e-6
            or (v["changed"]==0)!=(m["rate"]==0)):
            raise ContractError("graph reproduction mutation metrics")
    p=m["parent"]
    if (type(p) is not dict or set(p) not in ({"session","owner","artifact_sha256","material_sha256","kind","population_sha256","after"},
            {"session","owner","artifact_sha256","material_sha256","kind","population_sha256","after","local_experience"})
        or p["owner"]==m["id"] or p["kind"] not in (m["architecture"],CONTRACT)
        or type(p["after"]) is not dict or set(p["after"])!={"episode","receipt_sha256"}):
        raise ContractError("graph reproduction parent contract")
    identifier(p["session"]);identifier(p["owner"]);identifier(p["after"]["episode"])
    for k in ("artifact_sha256","material_sha256","population_sha256"):_hex(p[k])
    _hex(p["after"]["receipt_sha256"])
    from .graph_native_core import CONTRACT as PORT_CONTRACT,TAG
    if p["artifact_sha256"]!=_hash({"contract":PORT_CONTRACT,"material_sha256":p["material_sha256"],"kind":p["kind"],
        "count":m["count"],"tag":TAG,"device":"cpu"}):
        raise ContractError("graph reproduction parent identity")
    return shapes,size

def _supported_graph_key(cooperation,session,episode,count):
    from .fragment_multiport import unpack_ports
    from .graph_native_core import TAG
    from .reachability_protocol import decode
    raw=cooperation.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(session,episode)).fetchone()
    if raw is None:raise ContractError("graph experience receipt missing")
    parts=unpack_ports(json.loads(raw[0])["payload"],count)
    graphs=[p[1:] for p in parts if p[0]==TAG]
    for p in graphs:decode(p)
    # Distinct supported graph input, not arbitrary irrelevant port variation.
    return _hash(sorted(graphs)) if graphs else None

def observe_graph(cooperation,session,core,*,after_episode):
    """Reuse bounded own actual observations; exclude mere incompatible ports."""
    from .blind_fragment import observe,_proof,MIN_EXPERIENCE
    proof=observe(cooperation,session,core.id,core.artifact_sha256,after_episode=after_episode)
    if proof is None:return None
    seen=set();rows=[]
    for rec in proof["sources"]:
        key=_supported_graph_key(cooperation,session,rec["episode"],core.output_width)
        if key is not None and key not in seen:
            seen.add(key);rows.append(rec)
    if len(rows)<MIN_EXPERIENCE:return None
    return _proof(cooperation,session,core.id,core.artifact_sha256,rows,proof["after"])

def verify_parent_boundary(cooperation,session,m):
    _validate(m);p=m["parent"]
    if session!=p["session"]:raise ContractError("graph reproduction parent session")
    _,boundary=experience_boundary(cooperation,session,p["after"]["episode"],scope="graph reproduction")
    if boundary!=p["after"]:raise ContractError("graph reproduction parent receipt")
    raw=cooperation.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",
                               (session,boundary["episode"])).fetchone()
    r=json.loads(raw[0]);spec,sha=social_revisions.historical(social_revisions.history(cooperation.db,session),r)
    if sha!=p["population_sha256"] or spec["cores"].get(p["owner"])!=p["artifact_sha256"] or p["owner"] not in r.get("evaluated_members",r["members"]):
        raise ContractError("graph reproduction parent historical evaluation")
    if "local_experience" in p:
        from .blind_fragment import validate_experience
        obs=p["local_experience"];validate_experience(cooperation,obs)
        if (obs["session"],obs["owner"],obs["artifact_sha256"])!=(session,p["owner"],p["artifact_sha256"]) or "after" not in obs:
            raise ContractError("graph reproduction local proof identity")
        cutoff,_=experience_boundary(cooperation,session,boundary["episode"],scope="graph reproduction local proof")
        seen=set()
        for rec in obs["sources"]:
            rowid,_=experience_boundary(cooperation,session,rec["episode"],scope="graph reproduction local observation")
            key=_supported_graph_key(cooperation,session,rec["episode"],m["count"])
            if rowid>cutoff or key is None or key in seen:raise ContractError("graph reproduction local proof scope")
            seen.add(key)

class GraphDescendantKernel:
    """Closed original forward operators over complete descendant material."""
    def __init__(self,root,*,expected_sha256):
        self.root=Path(root).resolve();_hex(expected_sha256)
        try:
            path=self.root/"manifest.json"
            if path.stat().st_size>MAX_MANIFEST:raise ContractError("graph descendant manifest bound")
            raw=json.loads(path.read_text(encoding="utf-8"));m=raw["manifest"]
            if set(raw)!={"manifest","sha256"} or raw["sha256"]!=expected_sha256 or _hash(m)!=expected_sha256:
                raise ContractError("graph descendant manifest pin")
            shapes,size=_validate(m);p=self.root/"weights.safetensors"
            if p.stat().st_size!=m["file_bytes"] or digest(p)!=m["weights_sha256"]:
                raise ContractError("graph descendant material pin")
            t=load_file(str(p),device="cpu")
            if set(t)!=set(shapes) or any(tuple(t[k].shape)!=v or t[k].dtype!=torch.float32 or not torch.isfinite(t[k]).all() for k,v in shapes.items()):
                raise ContractError("graph descendant tensor contract")
            if digest(p)!=m["weights_sha256"]:raise ContractError("graph descendant material changed")
        except (OSError,ValueError,TypeError,KeyError) as e:
            raise ContractError("graph descendant artifact invalid") from e
        self.m=m;self.artifact_sha256=expected_sha256;self.t=t
        self._tensor_sha256={k:_hash(v.tolist()) for k,v in t.items()}
    def assert_live(self):
        if (digest(self.root/"weights.safetensors")!=self.m["weights_sha256"] or _hash(self.m)!=self.artifact_sha256
            or any(_hash(v.tolist())!=self._tensor_sha256[k] for k,v in self.t.items())):
            raise ContractError("graph descendant live identity")
    def forward(self,x,*,steps=11):
        cls=ReachabilityWeights if self.m["architecture"]==DIRECT else LearnedReachability
        return cls.forward(self,x,steps=steps)
    def predict(self,x,*,steps=11):return [int(v>.5) for v in self.forward(x,steps=steps).tolist()]

def stage_graph_expert(pop,session,output,*,parent_id,id,seed,rate=RATE,experience=None):
    """Explicit parent, exact live historical source; no automated promotion."""
    from .graph_native_core import GraphNativeCore
    identifier(id);identifier(parent_id)
    if (id in pop.cores or type(seed) is not int or not 0<=seed<2**63 or type(rate) not in (int,float)
        or rate not in (0.,RATE) or type(pop.cores.get(parent_id)) is not GraphNativeCore):
        raise ContractError("graph reproduction candidate")
    state=_source(pop,session);parent=pop.cores[parent_id]
    if state["episode_tail"] is None or parent_id in (state["residency"] or {}).get("archived",[]):
        raise ContractError("graph reproduction requires retained evaluated parent")
    population_sha=state["population_sha256"]
    parent_episode=state["episode_tail"][0]
    if experience is not None:
        from .blind_fragment import validate_experience
        validate_experience(pop._cooperation,experience)
        if ("after" not in experience or observe_graph(pop._cooperation,session,parent,after_episode=experience["after"]["episode"])!=experience):
            raise ContractError("graph reproduction local parent binding")
        # Latest actually supported observation, not an unrelated journal tail.
        parent_episode=experience["sources"][0]["episode"]
        population_sha=experience["sources"][0]["population_sha256"]
    _,boundary=experience_boundary(pop._cooperation,session,parent_episode,scope="graph reproduction")
    parent.assert_live();pm=parent._manifest();kind=pm["architecture"] if parent.kind==CONTRACT else parent.kind
    shapes,size=architecture(kind);t=parent._kernel.t
    zero=rms(t["message.w"]) or 1.
    proof={"session":session,"owner":parent_id,"artifact_sha256":parent.artifact_sha256,
        "material_sha256":parent.material_sha256,"kind":parent.kind,"population_sha256":population_sha,"after":boundary}
    if experience is not None:proof["local_experience"]=experience
    output=Path(output).resolve()
    if output.exists():raise ContractError("graph reproduction output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".graph-reproduction-",dir=output.parent))
    try:
        tensors={};metrics={}
        for k,v in sorted(t.items()):
            tensors[k],metrics[k]=mutate_tensor(v,seed=_seed(seed,k),rate=rate,zero_scale=zero)
        save_file(tensors,str(tmp/"weights.safetensors"))
        m={"contract":CONTRACT,"id":id,"architecture":kind,"count":parent.output_width,"status":STATUS,
            "seed":seed,"rate":rate,"zero_scale":zero,"parent":proof,"weights_sha256":digest(tmp/"weights.safetensors"),
            "file_bytes":(tmp/"weights.safetensors").stat().st_size,"weight_bytes":size,
            "shapes":{k:list(v) for k,v in shapes.items()},"metrics":metrics,"torch_version":str(torch.__version__)}
        pin=_hash(m);_write(tmp/"manifest.json",{"manifest":m,"sha256":pin})
        verify_parent_boundary(pop._cooperation,session,m)
        child=GraphNativeCore(tmp,expected_sha256=pin,count=parent.output_width);child.assert_live()
        if any(not torch.equal(v,child._kernel.t[k]) or v.data_ptr()==t[k].data_ptr() for k,v in tensors.items()):
            raise ContractError("graph reproduction reload or alias")
        child.release_weights();del child
        parent.assert_live()
        if _source(pop,session)!=state:raise ContractError("graph reproduction source changed")
        tmp.rename(output);return pin
    finally:
        if tmp.exists():shutil.rmtree(tmp)
