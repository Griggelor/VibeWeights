"""Independent material copies of complete experimental blind experts.

Every used native block, embedding and readout tensor is copied to a new
artifact directory. Architecture stays fixed. No parent tensor storage is
shared. External social heads retain neutral admission semantics.
"""
import json
import math
import random
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .execution_device import resolve_device
from .environment import identifier
from .factory import digest
from .qwen3_fragments import FragmentStore,_artifact,_config,_hash,_write
from .blind_fragment import (BlindNativePool,BlindFragmentCore,_plan,_source as native_source,
                             feature_width,THRESHOLD,FEATURE_DEFAULT)
from .social_learning import SocialPopulation
from .social_selection import _source
from .experience_boundary import experience_boundary
from . import social_revisions

CONTRACT="full-expert-mutation-v1"
STORE_CONTRACT="material-expert-native-v1"
RATE=.05
CHUNK=1024*1024
MAX_BYTES=2*1024**3

def _seed(seed,key):return int(_hash([seed,key])[:16],16)%2**63

def _chunks(t):
    x=t.detach().reshape(-1)
    for start in range(0,x.numel(),CHUNK):
        yield start,x[start:start+CHUNK]

def rms(t):
    return math.sqrt(math.fsum(float(v.double().square().sum()) for _,v in _chunks(t))/t.numel())

def mutate_tensor(t,*,seed,rate,zero_scale):
    """Bounded temporary memory, normalized noise over the entire tensor.

    The output is a newly allocated FP32 tensor even for the exact clone.
    All-zero tensors use the declared positive fallback scale.
    """
    if (not isinstance(t,torch.Tensor) or t.device.type!="cpu" or t.dtype not in
        (torch.float32,torch.float16,torch.bfloat16) or not 1<=t.numel()<=MAX_BYTES//4
        or type(seed) is not int or not 0<=seed<2**63 or type(rate) not in (int,float)
        or rate not in (0.,RATE) or not math.isfinite(zero_scale) or zero_scale<=0):
        raise ContractError("full mutation tensor contract")
    x=t.detach().contiguous().to(dtype=torch.float32)
    if not torch.isfinite(x).all():raise ContractError("full mutation nonfinite parent")
    original_rms=rms(x);reference=original_rms or zero_scale
    y=torch.empty_like(x)
    flat=y.reshape(-1)
    if not rate:flat.copy_(x.reshape(-1))
    else:
        g=torch.Generator().manual_seed(seed)
        noise_ss=math.fsum(float(torch.randn(v.shape,dtype=torch.float64,generator=g).square().sum())
                          for _,v in _chunks(x))
        scale=rate*reference/math.sqrt(noise_ss/x.numel())
        g=torch.Generator().manual_seed(seed)
        for start,v in _chunks(x):
            flat[start:start+v.numel()].copy_((v.double()+scale*torch.randn(v.shape,dtype=torch.float64,generator=g)).float())
    if not torch.isfinite(y).all():raise ContractError("full mutation nonfinite child")
    ss=0.;changed=0
    for start,v in _chunks(x):
        z=flat[start:start+v.numel()]
        ss+=float((z.double()-v.double()).square().sum());changed+=int(torch.count_nonzero(z!=v))
    actual=math.sqrt(ss/x.numel())/reference
    if abs(actual-rate)>1e-6 or y.data_ptr()==x.data_ptr():
        raise ContractError("full mutation realized scale")
    return y,{"elements":x.numel(),"changed":changed,"parent_rms":original_rms,
              "reference_rms":reference,"relative_delta":actual}

class MaterialStore(FragmentStore):
    """Only the child's own material tensors, with no parent fallback."""
    def __init__(self,root,*,expected_sha256,max_tokens,device="cpu"):
        self.root=Path(root).resolve();self.device=resolve_device(device);self.max_tokens=max_tokens
        env=json.loads((self.root/"native.json").read_text(encoding="utf-8"));m=env["manifest"]
        if (_hash(m)!=expected_sha256 or env["sha256"]!=expected_sha256 or m["contract"]!=STORE_CONTRACT
            or digest(self.root/"config.json")!=m["config_sha256"]
            or digest(self.root/"LICENSE")!=m["license_sha256"]):
            raise ContractError("full mutation native manifest")
        self.config=_config(self.root/"config.json")
        self.manifest=m
        plan=_plan(self,m["plan"]);indices={i for a,b in plan for i in range(a,b)}
        if (len(m["blocks"])!=self.config.num_hidden_layers
            or {i for i,b in enumerate(m["blocks"]) if b is not None}!=indices):
            raise ContractError("full mutation exact block coverage")
        entries=[m["embedding"],*(m["blocks"][i] for i in sorted(indices))]
        if sum(e["payload_bytes"] for e in entries)>MAX_BYTES:
            raise ContractError("full mutation material budget")
        # Validate all actual files at reconstruction, not just lazy-used blocks.
        for e in entries:
            p=self.root/(e["sha256"]+".safetensors")
            if not p.is_file() or p.stat().st_size!=e["file_bytes"] or digest(p)!=e["sha256"]:
                raise ContractError("full mutation native file integrity")

    def load_span(self,start,stop):
        if not 0<=start<stop<=len(self.manifest["blocks"]) or any(
            self.manifest["blocks"][i] is None for i in range(start,stop)):
            raise ContractError("full mutation absent block")
        return super().load_span(start,stop)

class FullExpertCore(BlindFragmentCore):
    """Same experimental population ABI; complete independent native store."""
    full_materialized=True
    def __init__(self,root,*,evidence_store,device="cpu"):
        self.root=Path(root).resolve()
        env=json.loads((self.root/"manifest.json").read_text(encoding="utf-8"));m=env["manifest"]
        if (_hash(m)!=env["sha256"] or m["contract"]!=CONTRACT or m["status"]!="EXPERIMENTAL_UNKNOWN_COMPETENCE"
            or m["creation"] not in ("FULL_EXPERT_CLONE","FULL_EXPERT_MUTATION") or m["threshold"]!=THRESHOLD
            or type(m["output_width"]) is not int or not 3<=m["output_width"]<=8
            or len(m["parents"])!=1):
            raise ContractError("full mutation expert manifest")
        self.m=m;self.id=identifier(m["id"]);self.artifact_sha256=env["sha256"];self.output_width=m["output_width"]
        self.evidence_store=evidence_store;self.feature_mode=m["source"].get("feature_mode",FEATURE_DEFAULT)
        self.pool=BlindNativePool(MaterialStore(self.root,expected_sha256=m["native_sha256"],
                    max_tokens=m["source"]["max_tokens"],device=device),separator=m["source"]["separator"])
        self.feature_width=feature_width(self.pool,self.output_width,self.feature_mode)
        self._t=None
        path=self.root/"adapter.safetensors"
        if path.stat().st_size>4*self.output_width*(self.feature_width+1)+65536 or digest(path)!=m["adapter_sha256"]:
            raise ContractError("full mutation adapter integrity")
        t=load_file(str(path));h=self.feature_width
        if (set(t)!={"w","b"} or t["w"].shape!=(self.output_width,h) or t["b"].shape!=(self.output_width,)
            or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in t.values())):
            raise ContractError("full mutation adapter tensor")
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})
        self._t={k:v.to(self.pool.store.device) for k,v in t.items()}
        self.assert_live();self._t=None

    def assert_live(self):
        m=self.m;p=m["parents"][0];parent=p["parent_manifest"];rate=m["rate"]
        if (_hash(m)!=self.artifact_sha256 or self.id!=m["id"] or self.output_width!=m["output_width"]
            or native_source(self.pool,m["plan"],self.feature_mode)!=m["source"]
            or _hash(self.pool.store.manifest)!=m["native_sha256"]
            or _hash(parent)!=p["artifact_sha256"] or parent["id"]!=p["owner"] or self.id==p["owner"]
            or parent["plan"]!=m["plan"] or parent["output_width"]!=m["output_width"]
            or parent["source"].get("feature_mode",FEATURE_DEFAULT)!=self.feature_mode
            or type(rate) not in (int,float) or rate not in (0.,RATE)
            or m["creation"]!=("FULL_EXPERT_MUTATION" if rate else "FULL_EXPERT_CLONE")
            or p["session"]!=identifier(p["session"])
            or _hash({k:v.tolist() for k,v in sorted(self.resident_adapter().items())})!=self._tensor_sha):
            raise ContractError("full mutation expert identity")
        _,boundary=experience_boundary(self.evidence_store,p["session"],p["after"]["episode"],scope="full mutation")
        raw=self.evidence_store.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",
                    (p["session"],boundary["episode"])).fetchone()
        spec,sha=social_revisions.historical(social_revisions.history(self.evidence_store.db,p["session"]),json.loads(raw[0]))
        if boundary!=p["after"] or sha!=p["population_sha256"] or spec["cores"].get(p["owner"])!=p["artifact_sha256"]:
            raise ContractError("full mutation historical parent")
        expected={"embedding/weight","adapter/w","adapter/b"}
        for i,b in enumerate(self.pool.store.manifest["blocks"]):
            if b is not None:expected.update(f"block/{i}/{k}" for k in b["tensors"])
        if set(m["metrics"])!=expected:raise ContractError("full mutation incomplete tensor coverage")
        for r in m["metrics"].values():
            if (not 0<=r["changed"]<=r["elements"] or not math.isfinite(r["reference_rms"])
                or r["reference_rms"]<=0 or not math.isfinite(r["relative_delta"])
                or abs(r["relative_delta"]-rate)>1e-6 or (not rate and r["changed"])):
                raise ContractError("full mutation metrics")

def choose_full_parent(pop,session,*,seed):
    if (not isinstance(pop,SocialPopulation) or pop.experimental_policy!="blind-fragment-v1"
        or pop.db.in_transaction or type(seed) is not int or not 0<=seed<2**63):
        raise ContractError("full mutation population")
    state=_source(pop,session);archived=set((state["residency"] or {}).get("archived",[]))
    eligible=sorted(k for k,c in pop.cores.items() if isinstance(c,BlindFragmentCore)
                    and k not in archived and c.pool.store.device.type=="cpu"
                    and not getattr(c.pool,'q8_experimental',False))
    return random.Random(seed).choice(eligible) if eligible and len(pop.cores)<32 else None

def stage_full_expert(pop,session,output,*,id,seed,rate=RATE):
    """Materialize complete same-architecture clone or 5% variant atomically."""
    identifier(id)
    if type(rate) not in (int,float) or rate not in (0.,RATE) or id in pop.cores:
        raise ContractError("full mutation candidate")
    owner=choose_full_parent(pop,session,seed=seed)
    if owner is None:return None
    state=_source(pop,session);parent=pop.cores[owner];parent.assert_live()
    _,boundary=experience_boundary(pop._cooperation,session,state["episode_tail"][0],scope="full mutation")
    store=parent.pool.store;plan=_plan(store,parent.m["plan"]);indices=[i for a,b in plan for i in range(a,b)]
    entries=[store.manifest["embedding"],*(store.manifest["blocks"][i] for i in indices)]
    if 4*(sum(e["parameters"] for e in entries)+sum(v.numel() for v in parent.t.values()))>MAX_BYTES:
        raise ContractError("full mutation material budget")
    output=Path(output).resolve()
    if output.exists():raise ContractError("full mutation output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".full-expert-",dir=output.parent));metrics={}
    # Declared fallback for completely zero-valued tensors (e.g. adapter bias).
    zero_scale=rms(parent.t["w"]) or 1/math.sqrt(parent.feature_width)
    def transform(prefix,ts):
        out={}
        for k,v in sorted(ts.items()):
            key=f"{prefix}/{k}"
            out[k],metrics[key]=mutate_tensor(v,seed=_seed(seed,key),rate=rate,zero_scale=zero_scale)
        return out
    try:
        for name in ("config.json","LICENSE"):shutil.copyfile(store.root/name,stage/name)
        embedding=_artifact(stage,transform("embedding",store._load(store.manifest["embedding"])))
        blocks=[None]*store.config.num_hidden_layers
        for i in indices:
            blocks[i]={"index":i,**_artifact(stage,transform(f"block/{i}",store._load(store.manifest["blocks"][i])))}
        t=transform("adapter",parent.t);save_file(t,str(stage/"adapter.safetensors"),metadata={"contract":CONTRACT})
        native={"contract":STORE_CONTRACT,"plan":plan,"embedding":embedding,"blocks":blocks,
                "config_sha256":digest(stage/"config.json"),"license_sha256":digest(stage/"LICENSE")}
        native_sha=_hash(native);_write(stage/"native.json",{"manifest":native,"sha256":native_sha})
        private=BlindNativePool(MaterialStore(stage,expected_sha256=native_sha,max_tokens=store.max_tokens),
                                separator=parent.pool.separator)
        proof={"session":session,"owner":owner,"artifact_sha256":parent.artifact_sha256,
               "parent_manifest":parent.m,"population_sha256":state["population_sha256"],"after":boundary}
        m={"contract":CONTRACT,"id":id,"source":native_source(private,plan,parent.feature_mode),
           "plan":plan,"output_width":parent.output_width,"seed":seed,"rate":rate,"zero_scale":zero_scale,
           "creation":"FULL_EXPERT_MUTATION" if rate else "FULL_EXPERT_CLONE","parents":[proof],
           "native_sha256":native_sha,"adapter_sha256":digest(stage/"adapter.safetensors"),
           "threshold":THRESHOLD,"metrics":metrics,"status":"EXPERIMENTAL_UNKNOWN_COMPETENCE",
           "scope":"ALL_USED_NATIVE_WEIGHTS_AND_ADAPTER","torch_version":str(torch.__version__)}
        _write(stage/"manifest.json",{"manifest":m,"sha256":_hash(m)})
        parent.assert_live()
        if _source(pop,session)!=state:raise ContractError("full mutation source changed")
        # Validate provenance before committing the directory.
        check=FullExpertCore(stage,evidence_store=pop._cooperation);check.assert_live();del check
        stage.rename(output);return m
    finally:
        if stage.exists():shutil.rmtree(stage)
