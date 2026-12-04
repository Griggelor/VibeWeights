"""Host-pinned local material registry for managed native checkpoint restart.

Closed set of constructors; no executable descriptors, imports, downloads,
or new admission. Root and expected digest are explicit trusted host inputs.
Shared kernel groups are preserved by instance, not deduplicated by path.
"""
import json
from pathlib import Path
from .abi import ContractError
from .graph_native_core import GraphNativeCore,CONTINUAL_KIND
from .graph_wsp_serial import GraphWspSerialCore
from .environment import identifier
from .coalition import Cooperation
from .qwen3_fragments import FragmentStore,_hash,_hex
from .blind_fragment import BlindFragmentCore,BlindNativePool
from .q8_population import Q8NativePool
from .full_expert_mutation import FullExpertCore
from .q8_reproduction import Q8FullExpertCore
from .looped_wsp import LoopedParityCore
from .looped_wsp_social import LoopedPortCore
from .olmicro_native import NativeOlmicroPrefix
from .olmicro_social import OlmicroPortCore,ExactTokenTransport,MATERIAL_SHA
from .native_application import NativeApplication
from .native_application_checkpoint import save_native_checkpoint,restore_native_checkpoint,LIMIT as CHECKPOINT_LIMIT
from .social_revisions import history
from .social_selection import _source

CONTRACT="native-material-registry-v1"
LIMIT=256*1024

def _path(root,value):
    if (type(value) is not str or not 1<=len(value)<=4096 or "\\" in value or ":" in value
        or any(p in ("",".","..") for p in value.split("/"))):
        raise ContractError("native registry relative path")
    p=root
    for part in value.split("/"):
        p=p/part
        if p.is_symlink():raise ContractError("native registry symlink")
    if not p.exists() or not p.resolve().is_relative_to(root):raise ContractError("native registry missing or escaped material")
    return p

def _relative(root,path):
    p=Path(path).absolute()
    try:rel=p.relative_to(root).as_posix()
    except ValueError as e:raise ContractError("native registry outside material root") from e
    _path(root,rel);return rel

def _root(root):
    p=Path(root).resolve()
    if not p.is_dir():raise ContractError("native registry material root")
    return p

def _capture(app,root,checkpoint):
    groups=[];cores=[];seen={}
    for owner,c in sorted(app.population.cores.items()):
        row={"id":owner,"artifact_sha256":c.artifact_sha256}
        if type(c) in (FullExpertCore,Q8FullExpertCore):
            key=c.pool;g={"kind":"full-q8" if type(c) is Q8FullExpertCore else "full-fp32",
                "device":str(key.store.device),"root":_relative(root,c.root)}
        elif type(c) is BlindFragmentCore and type(c.pool) in (BlindNativePool,Q8NativePool):
            key=c.pool;g={"kind":"qwen-q8" if type(key) is Q8NativePool else "qwen-fp32",
                "device":str(key.store.device),"store":_relative(root,key.store.root),"source_sha256":key.source_sha,
                "separator":key.separator,"max_tokens":key.store.max_tokens}
            if type(key) is Q8NativePool:
                g["materials"]={str(i):{"root":_relative(root,p),"sha256":sha}
                    for i,(p,sha,_) in sorted(key._materials.items())}
            row["root"]=_relative(root,c.root)
        elif type(c) is LoopedPortCore:
            key=c._kernel;g={"kind":"wsp","root":_relative(root,key._root),
                "device":str(key.device),"backend":key.backend}
            row.update(count=c.output_width,alphabet=list(c.alphabet),transport_sha256=c.transport_sha256)
        elif type(c) is OlmicroPortCore:
            key=c._kernel;g={"kind":"olmicro","material":_relative(root,key.material),"sha256":key.sha256,
                "config":json.loads(key._identity[1]),"device":str(key.device)}
            row.update(root=_relative(root,c.root),source_tokenizer=_relative(root,c._transport.source),
                target_tokenizer=_relative(root,c._transport.target),source_sha256=c._transport.spec["source_sha256"])
        elif type(c) is GraphNativeCore:
            key=c;g={"kind":"graph-recurrent","device":"cpu","root":_relative(root,c.root),"material_sha256":c.material_sha256}
            row["count"]=c.output_width
            if c.kind==CONTINUAL_KIND:
                from .graph_native_qualification import read_qualification
                g["qualification_sha256"]=read_qualification(app.population._cooperation,app.session,c)["sha256"]
        elif type(c) is GraphWspSerialCore:
            key=c;g={"kind":"graph-wsp-serial","device":"cpu","root":_relative(root,c.graph.root),
                "material_sha256":c.graph.material_sha256,"wsp_root":_relative(root,c.wsp._root),
                "bridge_root":_relative(root,c.bridge_root),"bridge_sha256":c.bridge_sha256}
            row["count"]=c.output_width
        else:raise ContractError("native registry unsupported core")
        if key not in seen:
            seen[key]=len(groups);groups.append(g)
        elif groups[seen[key]]!=g:raise ContractError("native registry inconsistent sharing")
        row["group"]=seen[key];cores.append(row)
    return {"contract":CONTRACT,"session":app.session,"checkpoint_sha256":checkpoint,
            "population_sha256":_hash(app.population.spec),"groups":groups,"cores":cores}

def save_registered_checkpoint(app,*,material_root,verifier_sha256):
    if not isinstance(app,NativeApplication) or app.population.db.in_transaction:
        raise ContractError("native registry idle application")
    root=_root(material_root);checkpoint=save_native_checkpoint(app,verifier_sha256=verifier_sha256)
    m=_capture(app,root,checkpoint);raw=json.dumps(m,sort_keys=True,separators=(",",":"),allow_nan=False)
    if len(raw.encode())>LIMIT:raise ContractError("native registry size")
    sha=_hash(m);db=app.population.db;db.execute("BEGIN IMMEDIATE")
    try:
        # Exact journal source remains bound by the existing checkpoint.
        row=db.execute("SELECT record FROM native_application_checkpoints_v1 WHERE session=? AND sha=?",(app.session,checkpoint)).fetchone()
        if row is None or _hash(json.loads(row[0]))!=checkpoint or json.loads(row[0])["source"]!=_source(app.population,app.session):
            raise ContractError("native registry checkpoint source changed")
        db.execute("""CREATE TABLE IF NOT EXISTS native_material_registries_v1(
            session TEXT NOT NULL, sha TEXT NOT NULL, record TEXT NOT NULL, PRIMARY KEY(session,sha))""")
        db.execute("INSERT OR IGNORE INTO native_material_registries_v1 VALUES(?,?,?)",(app.session,sha,raw))
        if db.execute("SELECT record FROM native_material_registries_v1 WHERE session=? AND sha=?",(app.session,sha)).fetchone()!=(raw,):
            raise ContractError("native registry collision or corruption")
        db.commit()
    except BaseException:db.rollback();raise
    return sha

def _read(db,table,session,sha,limit):
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone() is None:
        raise ContractError("native registry missing record")
    # table is chosen exclusively by internal caller, never descriptor text.
    row=db.execute(f"SELECT record FROM {table} WHERE session=? AND sha=? AND length(record)<=?",(session,sha,limit)).fetchone()
    if row is None:raise ContractError("native registry missing or oversized record")
    try:m=json.loads(row[0])
    except ValueError as e:raise ContractError("native registry record JSON") from e
    if _hash(m)!=sha:raise ContractError("native registry record integrity")
    return m

def restore_registered_checkpoint(cooperation,session,registry_sha256,*,material_root,oracle,oracle_id,verifier_sha256):
    if not isinstance(cooperation,Cooperation) or cooperation.db.in_transaction or not callable(oracle):
        raise ContractError("native registry idle restore")
    identifier(session);identifier(oracle_id);_hex(registry_sha256);_hex(verifier_sha256)
    root=_root(material_root);db=cooperation.db
    m=_read(db,"native_material_registries_v1",session,registry_sha256,LIMIT)
    if (set(m)!={"contract","session","checkpoint_sha256","population_sha256","groups","cores"}
        or m["contract"]!=CONTRACT or m["session"]!=session
        or type(m["groups"]) is not list or type(m["cores"]) is not list or not 1<=len(m["groups"])<=len(m["cores"])<=32):
        raise ContractError("native registry contract")
    cp=_read(db,"native_application_checkpoints_v1",session,_hex(m["checkpoint_sha256"]),CHECKPOINT_LIMIT)
    chain=history(db,session)
    if (not chain or chain[-1][1]!=m["population_sha256"] or chain[-1][0]!=cp["population"]
        or cp["session"]!=session or cp["oracle_id"]!=oracle_id or cp["verifier_sha256"]!=verifier_sha256):
        raise ContractError("native registry checkpoint binding")
    rows=m["cores"];groups=m["groups"]
    if (len(rows)!=len(cp["population"]["cores"]) or {r["id"]:r["artifact_sha256"] for r in rows}!=cp["population"]["cores"]
        or any(type(r["group"]) is not int or not 0<=r["group"]<len(groups) for r in rows)
        or set(r["group"] for r in rows)!=set(range(len(groups)))):
        raise ContractError("native registry core binding")
    # Validate closed descriptor shapes and every path before constructing kernels.
    for i,g in enumerate(groups):
        k=g["kind"]
        names={"qwen-fp32":{"kind","device","store","source_sha256","separator","max_tokens"},
               "qwen-q8":{"kind","device","store","source_sha256","separator","max_tokens","materials"},
               "full-fp32":{"kind","device","root"},"full-q8":{"kind","device","root"},
               "wsp":{"kind","device","root","backend"},
               "olmicro":{"kind","device","material","sha256","config"},
               "graph-recurrent":{"kind","device","root","material_sha256"},
               "graph-wsp-serial":{"kind","device","root","material_sha256","wsp_root","bridge_root","bridge_sha256"}}
        if k not in names or (set(g)!=names[k] and not (k=="graph-recurrent" and set(g)==names[k]|{"qualification_sha256"})):
            raise ContractError("native registry group kind or schema")
        if k.startswith("qwen"):
            _path(root,g["store"]);_hex(g["source_sha256"])
            if k=="qwen-q8":
                if type(g["materials"]) is not dict or not 1<=len(g["materials"])<=128:raise ContractError("native registry Q8 pins")
                for index,pin in g["materials"].items():
                    if not index.isdecimal() or str(int(index))!=index or set(pin)!={"root","sha256"}:raise ContractError("native registry Q8 pin")
                    _path(root,pin["root"]);_hex(pin["sha256"])
        elif k=="olmicro":
            _path(root,g["material"])
            if g["sha256"]!=MATERIAL_SHA:raise ContractError("native registry Olmicro material pin")
        else:
            _path(root,g["root"])
            if k=="wsp" and (g["backend"] not in ("numpy","torch") or g["backend"]=="numpy" and g["device"]!="cpu"):
                raise ContractError("native registry WSP backend")
            if k=="graph-recurrent":
                _hex(g["material_sha256"])
                if "qualification_sha256" in g:_hex(g["qualification_sha256"])
                if g["device"]!="cpu":raise ContractError("native registry graph device")
            if k=="graph-wsp-serial":
                _hex(g["material_sha256"]);_hex(g["bridge_sha256"]);_path(root,g["wsp_root"]);_path(root,g["bridge_root"])
                if g["device"]!="cpu":raise ContractError("native registry serial device")
            if (k.startswith("full") or k in ("graph-recurrent","graph-wsp-serial")) and sum(r["group"]==i for r in rows)!=1:
                raise ContractError("native registry private material sharing")
    for r in rows:
        k=groups[r["group"]]["kind"];base={"id","artifact_sha256","group"}
        extra=({"root"} if k.startswith("qwen") else {"count","alphabet","transport_sha256"} if k=="wsp" else
            {"root","source_tokenizer","target_tokenizer","source_sha256"} if k=="olmicro" else {"count"} if k in ("graph-recurrent","graph-wsp-serial") else set())
        if set(r)!=base|extra:raise ContractError("native registry core schema")
        for field in ("root","source_tokenizer","target_tokenizer"):
            if field in r:_path(root,r[field])
    kernels=[]
    for g in groups:
        k=g["kind"]
        if k.startswith("qwen"):
            store=FragmentStore(_path(root,g["store"]),device=g["device"],max_tokens=g["max_tokens"])
            if _hash(store.manifest)!=g["source_sha256"]:raise ContractError("native registry Qwen source pin")
            if k=="qwen-q8":
                pins={int(i):(_path(root,p["root"]),p["sha256"]) for i,p in g["materials"].items()}
                kernel=Q8NativePool(store,separator=g["separator"],materials=pins)
            else:kernel=BlindNativePool(store,separator=g["separator"])
        elif k=="wsp":kernel=LoopedParityCore(_path(root,g["root"]),device=None if g["backend"]=="numpy" else g["device"])
        elif k=="olmicro":kernel=NativeOlmicroPrefix(g["config"],_path(root,g["material"]),expected_sha256=g["sha256"],device=g["device"])
        else:kernel=None
        kernels.append(kernel)
    cores=[]
    for r in rows:
        g=groups[r["group"]];k=g["kind"];kernel=kernels[r["group"]]
        if k.startswith("qwen"):c=BlindFragmentCore(kernel,_path(root,r["root"]),evidence_store=cooperation)
        elif k=="wsp":c=LoopedPortCore(r["id"],kernel,count=r["count"],alphabet=r["alphabet"],transport_sha256=r["transport_sha256"])
        elif k=="olmicro":
            transport=ExactTokenTransport(_path(root,r["source_tokenizer"]),_path(root,r["target_tokenizer"]),source_sha256=r["source_sha256"])
            c=OlmicroPortCore(kernel,transport,_path(root,r["root"]))
        elif k=="graph-recurrent":c=GraphNativeCore(_path(root,g["root"]),expected_sha256=g["material_sha256"],count=r["count"])
        elif k=="graph-wsp-serial":c=GraphWspSerialCore(r["id"],_path(root,g["root"]),graph_sha256=g["material_sha256"],
            wsp_root=_path(root,g["wsp_root"]),bridge_root=_path(root,g["bridge_root"]),bridge_sha256=g["bridge_sha256"],count=r["count"])
        else:
            cls=Q8FullExpertCore if k=="full-q8" else FullExpertCore
            c=cls(_path(root,g["root"]),evidence_store=cooperation,device=g["device"])
        if c.id!=r["id"] or c.artifact_sha256!=r["artifact_sha256"]:raise ContractError("native registry reconstructed core identity")
        if type(c) is GraphNativeCore:
            if c.kind==CONTINUAL_KIND:
                from .graph_native_qualification import read_qualification
                if "qualification_sha256" not in g:raise ContractError("continual registry qualification missing")
                read_qualification(cooperation,session,c,expected_sha256=g["qualification_sha256"])
            elif "qualification_sha256" in g:raise ContractError("legacy graph qualification descriptor")
        cores.append(c)
    # Constructors may transiently load weights. Return a cold application,
    # never silently prepare active residency. Checkpoint validates topology.
    for c in cores:
        if isinstance(c,BlindFragmentCore):c.release_adapter();c.pool.trim([])
        elif isinstance(c,OlmicroPortCore):c.release_adapter()
        elif isinstance(c,GraphWspSerialCore):c.release_weights()
    for kernel in kernels:
        if isinstance(kernel,(NativeOlmicroPrefix,LoopedParityCore)):kernel.release_weights()
    return restore_native_checkpoint(cooperation,session,m["checkpoint_sha256"],cores=cores,oracle=oracle,
            oracle_id=oracle_id,verifier_sha256=verifier_sha256)
