"""Complete independent Q8 descendants, not FP32 fallback or adapter-only mutation.

CPU staging is explicit; execution uses the existing Q8 pool and resource
contracts. A new material store has its own embedding and packed blocks.
The recorded parent is historical provenance, not a runtime dependency.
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
from .factory import digest
from .environment import identifier
from .execution_device import resolve_device
from .qwen3_fragments import FragmentStore,_artifact,_config,_hash,_write,_hex
from .blind_fragment import BlindFragmentCore,_plan,_source as native_source,feature_width,FEATURE_DEFAULT,THRESHOLD
from .q8_material import CONTRACT as BLOCK_CONTRACT,inspect_q8_block,load_q8_block
from .q8_linear import GROUP,TILE
from .q8_population import Q8NativePool
from .full_expert_mutation import mutate_tensor,rms,_seed,RATE,MAX_BYTES
from .social_learning import SocialPopulation
from .social_selection import _source
from .experience_boundary import experience_boundary
from . import social_revisions

CONTRACT="full-q8-expert-v1"
STORE_CONTRACT="material-q8-expert-native-v1"
MAX_QUANT_ERROR=.025

def _read(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size>4*1024**2:
        raise ContractError("Q8 descendant manifest file")
    try:return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError,TypeError) as e:raise ContractError("Q8 descendant manifest JSON") from e

def _file(path,entry):
    if (not path.is_file() or path.is_symlink() or path.stat().st_size!=entry["file_bytes"]
        or digest(path)!=entry["sha256"]):raise ContractError("Q8 descendant material file integrity")

def _decode(p,s):
    return (p.float().reshape(p.shape[0],-1,GROUP)*s.unsqueeze(-1)).reshape(p.shape)

def _quantize(w):
    g=w.reshape(w.shape[0],-1,GROUP);m=g.abs().amax(dim=-1)
    s=torch.where(m>0,m/127,torch.ones_like(m))
    if (s<=0).any() or not torch.isfinite(s).all():raise ContractError("Q8 descendant scale")
    return torch.round(g/s.unsqueeze(-1)).clamp(-127,127).to(torch.int8).reshape(w.shape),s

def _transform_block(t,*,seed,rate,zero_scale,prefix):
    """Mutate decoded logical weights; exact clones preserve packed bytes."""
    out={};metrics={}
    for k,v in sorted(t.items()):
        if k.endswith(".scales"):continue
        if k.endswith(".packed"):
            stem=k[:-len(".packed")];sk=stem+".scales";key=prefix+"/"+stem+".weight"
            x=_decode(v,t[sk]);y,m=mutate_tensor(x,seed=_seed(seed,key),rate=rate,zero_scale=zero_scale)
            p,s=_quantize(y) if rate else (v.clone(),t[sk].clone())
            z=_decode(p,s);ref=m["reference_rms"]
            error=rms(z-y)/ref;actual=rms(z-x)/ref
            if (error>MAX_QUANT_ERROR or abs(actual-rate)>error+1e-6 or
                (rate and not actual>0) or (not rate and (actual or error))):
                raise ContractError("Q8 descendant realized quantization bound")
            out[k]=p;out[sk]=s
            metrics[key]={**m,"changed":int(torch.count_nonzero(z!=x)),"relative_delta":actual,
                          "prequant_delta":m["relative_delta"],"quantization_error":error,"quantized":True}
        else:
            key=prefix+"/"+k
            out[k],m=mutate_tensor(v,seed=_seed(seed,key),rate=rate,zero_scale=zero_scale)
            metrics[key]={**m,"prequant_delta":m["relative_delta"],"quantization_error":0.,"quantized":False}
    if set(out)!=set(t):raise ContractError("Q8 descendant block coverage")
    return out,metrics

class Q8ChildStore(FragmentStore):
    """Owns only descendant embedding and Q8 material; FP32 span load forbidden."""
    def __init__(self,root,*,expected_sha256,max_tokens,device="cpu"):
        self.root=Path(root).resolve();self.device=resolve_device(device);self.max_tokens=max_tokens
        e=_read(self.root/"native.json");m=e["manifest"]
        if (_hash(m)!=expected_sha256 or e["sha256"]!=expected_sha256 or m["contract"]!=STORE_CONTRACT
            or digest(self.root/"config.json")!=m["config_sha256"] or digest(self.root/"LICENSE")!=m["license_sha256"]
            or type(max_tokens) is not int or not 1<=max_tokens<=128):
            raise ContractError("Q8 descendant native identity")
        self.config=_config(self.root/"config.json");self.manifest=m
        indices={i for a,b in _plan(self,m["plan"]) for i in range(a,b)}
        if len(m["blocks"])!=self.config.num_hidden_layers or {i for i,v in enumerate(m["blocks"]) if v is not None}!=indices:
            raise ContractError("Q8 descendant native coverage")
        embedding=m["embedding"]
        _file(self.root/(_hex(embedding["sha256"])+".safetensors"),embedding)
        if embedding["tensors"]!={"weight":{"shape":[self.config.vocab_size,self.config.hidden_size],"dtype":"torch.float32"}}:
            raise ContractError("Q8 descendant embedding shape")
        total=embedding["payload_bytes"]
        for i in indices:
            b=m["blocks"][i];_file(self.root/"q8"/str(i)/"block.safetensors",b);total+=b["payload_bytes"]
        if type(total) is not int or not 0<total<=MAX_BYTES:raise ContractError("Q8 descendant material budget")

    def load_span(self,start,stop):
        raise ContractError("Q8 descendant has no FP32 block fallback")

class Q8FullExpertCore(BlindFragmentCore):
    full_materialized=True
    def __init__(self,root,*,evidence_store,device="cpu"):
        self.root=Path(root).resolve();e=_read(self.root/"manifest.json");m=e["manifest"]
        if (_hash(m)!=e["sha256"] or m["contract"]!=CONTRACT or m["status"]!="EXPERIMENTAL_UNKNOWN_COMPETENCE"
            or m["threshold"]!=THRESHOLD or type(m["output_width"]) is not int or not 3<=m["output_width"]<=8
            or len(m["parents"])!=1):raise ContractError("Q8 descendant expert manifest")
        self.m=m;self.id=identifier(m["id"]);self.artifact_sha256=e["sha256"];self.output_width=m["output_width"]
        self.evidence_store=evidence_store;self.feature_mode=m["source"].get("feature_mode",FEATURE_DEFAULT)
        store=Q8ChildStore(self.root,expected_sha256=m["native_sha256"],max_tokens=m["source"]["max_tokens"],device=device)
        pins={int(i):(self.root/"q8"/i,sha) for i,sha in m["pins"].items()}
        if set(pins)!={i for a,b in m["plan"] for i in range(a,b)}:raise ContractError("Q8 descendant pin coverage")
        self.pool=Q8NativePool(store,separator=m["source"]["separator"],materials=pins)
        self.feature_width=feature_width(self.pool,self.output_width,self.feature_mode)
        self._t=None;path=self.root/"adapter.safetensors"
        if not path.is_file() or path.is_symlink() or path.stat().st_size>4*self.output_width*(self.feature_width+1)+65536 or digest(path)!=m["adapter_sha256"]:
            raise ContractError("Q8 descendant adapter integrity")
        t=load_file(str(path));h=self.feature_width
        if set(t)!={"w","b"} or t["w"].shape!=(self.output_width,h) or t["b"].shape!=(self.output_width,) or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in t.values()):
            raise ContractError("Q8 descendant adapter tensor")
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})
        self.assert_live();self._t=None

    def assert_live(self):
        m=self.m;p=m["parents"][0];parent=p["parent_manifest"];rate=m["rate"]
        if (_hash(m)!=self.artifact_sha256 or self.id!=m["id"] or self.output_width!=m["output_width"]
            or native_source(self.pool,m["plan"],self.feature_mode)!=m["source"]
            or _hash(parent)!=p["artifact_sha256"] or parent["id"]!=p["owner"] or self.id==p["owner"]
            or "q8_material" not in parent["source"] or parent["plan"]!=m["plan"]
            or parent["output_width"]!=m["output_width"] or parent["source"].get("feature_mode",FEATURE_DEFAULT)!=self.feature_mode
            or type(rate) not in (int,float) or rate not in (0.,RATE)
            or m["creation"]!=("FULL_Q8_MUTATION" if rate else "FULL_Q8_CLONE")
            or _hash({k:v.tolist() for k,v in sorted(self.resident_adapter().items())})!=self._tensor_sha):
            raise ContractError("Q8 descendant expert identity")
        _,boundary=experience_boundary(self.evidence_store,p["session"],p["after"]["episode"],scope="Q8 descendant")
        raw=self.evidence_store.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",(p["session"],boundary["episode"])).fetchone()
        spec,sha=social_revisions.historical(social_revisions.history(self.evidence_store.db,p["session"]),json.loads(raw[0]))
        if boundary!=p["after"] or sha!=p["population_sha256"] or spec["cores"].get(p["owner"])!=p["artifact_sha256"]:
            raise ContractError("Q8 descendant historical parent")
        if "local_experience" in p:
            from .blind_fragment import validate_experience
            exp=p["local_experience"];validate_experience(self.evidence_store,exp)
            if (exp["session"]!=p["session"] or exp["owner"]!=p["owner"] or exp["artifact_sha256"]!=p["artifact_sha256"]
                or "after" not in exp):raise ContractError("Q8 descendant local experience binding")
            cutoff,_=experience_boundary(self.evidence_store,p["session"],p["after"]["episode"],scope="Q8 descendant")
            for row in exp["sources"]:
                pos,_=experience_boundary(self.evidence_store,p["session"],row["episode"],scope="Q8 local experience")
                if pos>cutoff:raise ContractError("Q8 descendant future experience")
        expected={"embedding/weight":False,"adapter/w":False,"adapter/b":False}
        for i,b in enumerate(self.pool.store.manifest["blocks"]):
            if b is not None:
                for k in b["keys"]:
                    if k.endswith(".scales"):continue
                    quant=k.endswith(".packed")
                    expected[f"block/{i}/"+(k[:-7]+".weight" if quant else k)]=quant
        if set(m["metrics"])!=set(expected):raise ContractError("Q8 descendant incomplete tensor coverage")
        for k,r in m["metrics"].items():
            if (r["quantized"] is not expected[k] or not 0<=r["changed"]<=r["elements"]
                or not all(math.isfinite(r[n]) for n in ("reference_rms","relative_delta","prequant_delta","quantization_error"))
                or r["reference_rms"]<=0 or abs(r["prequant_delta"]-rate)>1e-6
                or not 0<=r["quantization_error"]<=(MAX_QUANT_ERROR if expected[k] else 0)
                or abs(r["relative_delta"]-rate)>r["quantization_error"]+1e-6
                or (rate and (not r["changed"] or r["relative_delta"]<=0))
                or (not rate and (r["changed"] or r["relative_delta"] or r["quantization_error"]))):
                raise ContractError("Q8 descendant metrics")

def eligible_q8_parents(pop,session):
    """Read-only material eligibility; no task labels or utility ranking."""
    if (not isinstance(pop,SocialPopulation) or pop.experimental_policy!="blind-fragment-v1" or pop.db.in_transaction
        ):raise ContractError("Q8 descendant population")
    state=_source(pop,session);archived=set((state["residency"] or {}).get("archived",[]))
    eligible=sorted(k for k,c in pop.cores.items() if isinstance(c,BlindFragmentCore)
        and isinstance(c.pool,Q8NativePool) and c.pool.store.device.type=="cpu" and k not in archived)
    return eligible if len(pop.cores)<32 else []

def choose_q8_parent(pop,session,*,seed):
    if type(seed) is not int or not 0<=seed<2**63:raise ContractError("Q8 descendant seed")
    eligible=eligible_q8_parents(pop,session)
    return random.Random(seed).choice(eligible) if eligible else None

def stage_q8_expert(pop,session,output,*,id,seed,rate=RATE,parent_id=None,experience=None):
    identifier(id)
    if type(rate) not in (int,float) or rate not in (0.,RATE) or id in pop.cores:raise ContractError("Q8 descendant candidate")
    if type(seed) is not int or not 0<=seed<2**63:raise ContractError("Q8 descendant seed")
    if parent_id is None:
        if experience is not None:raise ContractError("Q8 local parent binding")
        owner=choose_q8_parent(pop,session,seed=seed)
        if owner is None:return None
    else:
        from .blind_fragment import validate_experience,observe
        owner=identifier(parent_id)
        if owner not in eligible_q8_parents(pop,session) or type(experience) is not dict:
            raise ContractError("Q8 local parent eligibility")
        validate_experience(pop._cooperation,experience)
        if (experience["session"]!=session or experience["owner"]!=owner
            or experience["artifact_sha256"]!=pop.identities[owner] or "after" not in experience
            or observe(pop._cooperation,session,owner,pop.identities[owner],after_episode=experience["after"]["episode"])!=experience):
            raise ContractError("Q8 local parent binding")
    state=_source(pop,session);parent=pop.cores[owner];parent.assert_live()
    _,boundary=experience_boundary(pop._cooperation,session,state["episode_tail"][0],scope="Q8 descendant")
    store=parent.pool.store;plan=_plan(store,parent.m["plan"]);indices=[i for a,b in plan for i in range(a,b)]
    if 4*store.manifest["embedding"]["parameters"]+sum(parent.pool.required_block_bytes(i) for i in indices)+4*parent.output_width*(parent.feature_width+1)>MAX_BYTES:
        raise ContractError("Q8 descendant material budget")
    output=Path(output).resolve()
    if output.exists():raise ContractError("Q8 descendant output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".q8-expert-",dir=output.parent));metrics={}
    zero_scale=rms(parent.t["w"]) or 1/math.sqrt(parent.feature_width)
    def transform(prefix,ts):
        out={}
        for k,v in sorted(ts.items()):
            key=prefix+"/"+k
            out[k],m=mutate_tensor(v,seed=_seed(seed,key),rate=rate,zero_scale=zero_scale)
            metrics[key]={**m,"prequant_delta":m["relative_delta"],"quantization_error":0.,"quantized":False}
        return out
    try:
        for name in ("config.json","LICENSE"):shutil.copyfile(store.root/name,stage/name)
        embedding=_artifact(stage,transform("embedding",store._load(store.manifest["embedding"])))
        blocks=[None]*store.config.num_hidden_layers
        for i in indices:
            root,sha,_=parent.pool._entry(i)
            # Validate actual parent Q8 architecture and payload, no original FP32 access.
            layer=load_q8_block(store,i,root,expected_sha256=sha).layers[0]
            t,m=_transform_block(layer.state_dict(),seed=seed,rate=rate,zero_scale=zero_scale,prefix=f"block/{i}")
            metrics.update(m);dst=stage/"q8"/str(i);dst.mkdir(parents=True)
            file=dst/"block.safetensors";save_file(t,str(file))
            blocks[i]={"index":i,"sha256":digest(file),"file_bytes":file.stat().st_size,
                       "payload_bytes":sum(v.numel()*v.element_size() for v in t.values()),"keys":sorted(t)}
            del layer,t
        t=transform("adapter",parent.t);save_file(t,str(stage/"adapter.safetensors"),metadata={"contract":CONTRACT})
        native={"contract":STORE_CONTRACT,"plan":plan,"embedding":embedding,"blocks":blocks,
                "config_sha256":digest(stage/"config.json"),"license_sha256":digest(stage/"LICENSE")}
        native_sha=_hash(native);_write(stage/"native.json",{"manifest":native,"sha256":native_sha})
        pins={}
        for i in indices:
            b=blocks[i];m={"contract":BLOCK_CONTRACT,"experimental_only":True,
                "source":{"store_sha256":native_sha,"block_sha256":b["sha256"],"index":i},
                "group":GROUP,"tile":TILE,"file_sha256":b["sha256"],"file_bytes":b["file_bytes"],"payload_bytes":b["payload_bytes"]}
            pins[str(i)]=_hash(m);_write(stage/"q8"/str(i)/"manifest.json",{"manifest":m,"sha256":pins[str(i)]})
        private=Q8NativePool(Q8ChildStore(stage,expected_sha256=native_sha,max_tokens=store.max_tokens),
                             separator=parent.pool.separator,materials={int(i):(stage/"q8"/i,sha) for i,sha in pins.items()})
        proof={"session":session,"owner":owner,"artifact_sha256":parent.artifact_sha256,
               "parent_manifest":parent.m,"population_sha256":state["population_sha256"],"after":boundary}
        if experience is not None:proof["local_experience"]=experience
        m={"contract":CONTRACT,"id":id,"source":native_source(private,plan,parent.feature_mode),
           "plan":plan,"output_width":parent.output_width,"seed":seed,"rate":rate,"zero_scale":zero_scale,
           "creation":"FULL_Q8_MUTATION" if rate else "FULL_Q8_CLONE","parents":[proof],"pins":pins,
           "native_sha256":native_sha,"adapter_sha256":digest(stage/"adapter.safetensors"),"threshold":THRESHOLD,
           "metrics":metrics,"status":"EXPERIMENTAL_UNKNOWN_COMPETENCE","scope":"ALL_USED_DECODED_NATIVE_WEIGHTS_AND_ADAPTER",
           "torch_version":str(torch.__version__)}
        _write(stage/"manifest.json",{"manifest":m,"sha256":_hash(m)})
        parent.assert_live()
        if _source(pop,session)!=state:raise ContractError("Q8 descendant source changed")
        check=Q8FullExpertCore(stage,evidence_store=pop._cooperation);check.assert_live()
        # Validate all staged Q8 blocks before atomic publish.
        check.pool.ensure_plans([plan]);check.pool.trim([]);check.release_adapter();del check
        stage.rename(output);return m
    finally:
        if stage.exists():shutil.rmtree(stage)
