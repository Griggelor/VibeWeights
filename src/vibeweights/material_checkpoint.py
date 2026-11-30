"""Material directory checkpoints for complete independent experts.

No ZIP size workaround, no symlinks or delta-only representation. Every
full-material core is copied to independently verified SafeTensors files.
Nonmaterial baseline cores are externally supplied by their pinned prior
checkpoint; source/spec parity is required before continuation.
"""
import json
import shutil
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .qwen3_fragments import _hash,_write
from .coalition import Cooperation
from .social_learning import SocialPopulation
from .social_selection import _source
from .full_expert_mutation import FullExpertCore

CONTRACT="material-population-checkpoint-v1"
MAX_BYTES=8*1024**3
MAX_FILES=512

def _safe(name):
    if (type(name) is not str or "\\" in name or ":" in name or
        any(p in ("",".","..") for p in name.split("/"))):
        raise ContractError("material checkpoint path")
    return name

def _file(path):
    if path.is_symlink() or not path.is_file():raise ContractError("material checkpoint regular file")
    return {"bytes":path.stat().st_size,"sha256":digest(path)}

def _core_names(core):
    native=core.pool.store.manifest
    entries=[native["embedding"],*(v for v in native["blocks"] if v is not None)]
    return {"manifest.json","native.json","config.json","LICENSE","adapter.safetensors",
            *(e["sha256"]+".safetensors" for e in entries)}

def seal_material_checkpoint(pop,session,output,*,report):
    if not isinstance(pop,SocialPopulation) or pop.db.in_transaction or not isinstance(report,dict):
        raise ContractError("material checkpoint source")
    identifier(session);source=_source(pop,session)
    if report.get("status")!="COMPLETED" or report.get("source_after")!=source:
        raise ContractError("material checkpoint generation report")
    output=Path(output).resolve()
    if output.exists():raise ContractError("material checkpoint output exists")
    material={k:c for k,c in sorted(pop.cores.items()) if isinstance(c,FullExpertCore)}
    entries={}
    for owner,c in material.items():
        c.assert_live()
        # Verify the files again (not just cached execution objects).
        checked=FullExpertCore(c.root,evidence_store=pop._cooperation)
        if checked.artifact_sha256!=c.artifact_sha256:raise ContractError("material checkpoint expert identity")
        del checked
        for name in sorted(_core_names(c)):
            f=c.root/name
            if f.is_symlink() or not f.is_file():raise ContractError("material checkpoint source file")
            entries[f"experts/{owner}/{name}"]=f
    if len(entries)+2>MAX_FILES or sum(p.stat().st_size for p in entries.values())>MAX_BYTES:
        raise ContractError("material checkpoint budget")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".material-checkpoint-",dir=output.parent))
    try:
        # SQLite's backup API includes committed WAL state in a standalone DB.
        with closing(sqlite3.connect(stage/"population.sqlite")) as db:pop.db.backup(db)
        _write(stage/"generation-report.json",report)
        files={}
        for name,p in entries.items():
            dest=stage/_safe(name);dest.parent.mkdir(parents=True,exist_ok=True)
            before=_file(p);shutil.copyfile(p,dest)
            if _file(dest)!=before or _file(p)!=before:raise ContractError("material checkpoint copy changed")
            files[name]=before
        for name in ("population.sqlite","generation-report.json"):files[name]=_file(stage/name)
        if sum(v["bytes"] for v in files.values())>MAX_BYTES:raise ContractError("material checkpoint budget")
        m={"contract":CONTRACT,"session":session,"source":source,"spec":pop.spec,
           "material":{k:c.artifact_sha256 for k,c in material.items()},
           "external_cores":{k:v for k,v in pop.identities.items() if k not in material},
           "files":files}
        sha=_hash(m);_write(stage/"checkpoint.json",{"manifest":m,"sha256":sha})
        if _source(pop,session)!=source:raise ContractError("material checkpoint source changed")
        stage.rename(output);return {"sha256":sha,"manifest":m}
    finally:
        if stage.exists():shutil.rmtree(stage)

def verify_material_checkpoint(root,*,expected_sha256):
    root=Path(root)
    if root.is_symlink() or not root.is_dir():raise ContractError("material checkpoint directory")
    path=root/"checkpoint.json"
    if path.is_symlink() or not path.is_file() or path.stat().st_size>4*1024**2:
        raise ContractError("material checkpoint manifest size")
    try:
        env=json.loads(path.read_text(encoding="utf-8"));m=env["manifest"]
        if (_hash(m)!=expected_sha256 or env["sha256"]!=expected_sha256 or m["contract"]!=CONTRACT
            or type(m["files"]) is not dict or not 2<=len(m["files"])<=MAX_FILES
            or sum(v["bytes"] for v in m["files"].values())>MAX_BYTES
            or set(m["material"])&set(m["external_cores"])
            or {**m["material"],**m["external_cores"]}!=m["spec"]["cores"]):
            raise ContractError("material checkpoint manifest")
        actual=set()
        for f in root.rglob("*"):
            if f.is_symlink():raise ContractError("material checkpoint symlink")
            if f.is_file():actual.add(f.relative_to(root).as_posix())
            elif not f.is_dir():raise ContractError("material checkpoint regular file")
            if len(actual)>MAX_FILES+1:raise ContractError("material checkpoint file count")
        if actual!=set(m["files"])|{"checkpoint.json"}:
            raise ContractError("material checkpoint exact file set")
        for name,row in m["files"].items():
            f=root/_safe(name)
            if f.stat().st_size!=row["bytes"] or _file(f)!=row:
                raise ContractError("material checkpoint member integrity")
        report=json.loads((root/"generation-report.json").read_text(encoding="utf-8"))
        if report["status"]!="COMPLETED" or report["source_after"]!=m["source"]:
            raise ContractError("material checkpoint report source")
    except ContractError:raise
    except (KeyError,ValueError,TypeError) as e:raise ContractError("material checkpoint manifest integrity") from e
    return m

def restore_material_checkpoint(root,*,expected_sha256,runtime_db,base_factory):
    """Restore a mutable DB copy; original sealed material files stay immutable.

    base_factory(Cooperation) must rebuild only pinned nonmaterial cores.
    Returned Cooperation is owned by the caller.
    """
    root=Path(root);m=verify_material_checkpoint(root,expected_sha256=expected_sha256);root=root.resolve()
    dbpath=Path(runtime_db).resolve()
    if dbpath.exists() or root in dbpath.parents:raise ContractError("material checkpoint runtime path")
    dbpath.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/"population.sqlite",dbpath)
    if _file(dbpath)!=m["files"]["population.sqlite"]:
        raise ContractError("material checkpoint runtime copy")
    db=Cooperation(dbpath)
    try:
        base=list(base_factory(db))
        if {c.id:c.artifact_sha256 for c in base}!=m["external_cores"]:
            raise ContractError("material checkpoint external identities")
        material=[]
        for owner,sha in sorted(m["material"].items()):
            identifier(owner);c=FullExpertCore(root/"experts"/owner,evidence_store=db)
            if c.id!=owner or c.artifact_sha256!=sha:raise ContractError("material checkpoint expert identity")
            material.append(c)
        s=m["spec"]
        p=SocialPopulation(db,[*base,*material],width=s["width"],credit_policy=s.get("credit_policy","leave-one-out-v1"),
            impulse_source_sha256=s.get("impulse_source_sha256"),head_policy=s.get("head_policy","online-sgd-v1"),
            reference_abi=s.get("reference_abi"),self_credit_policy=s.get("self_credit_policy","magnitude-v1"),
            experimental_policy=s.get("experimental_policy"))
        if p.spec!=s or _source(p,m["session"])!=m["source"]:
            raise ContractError("material checkpoint restored source")
        return db,p
    except BaseException:
        db.close();raise
