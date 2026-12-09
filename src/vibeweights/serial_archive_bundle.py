"""Portable serial archive evidence: reuse bounded, externally pinned ZIP format.

No executable verifier or pickled objects in the package. A trusted host supplies
the independent oracle factory at verification/restore. Seal exact SQLite
snapshots, material files and ordered selection cohort; never mutate source
population or load any native model while sealing or staging.
"""
import json
import sqlite3
import tempfile
import shutil
from contextlib import closing
from pathlib import Path

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .factory import digest
from .evolution_checkpoint import write_checkpoint,read_checkpoint,MAX_BYTES
from .native_material_registry import _root,_path
from .managed_serial_application import _idle,_get,validate_material
from .managed_expanded_serial import _event
from .social_revisions import history
from .social_selection import residency_snapshot
from .serial_archive import _archive_boundary,CONTRACT as ARCHIVE,CHECKPOINT,require
from .serial_selection_readback import read_serial_selection_evidence
from .serial_archive_restore import archived_descriptor,restore_archived

CONTRACT="serial-archive-portable-v1"
DBS=("population.sqlite","source.sqlite","audit.sqlite")
COHORT="selection-cohort.json"
WSP_FILES=("weights/networks/parity.json","weights/networks/parity.npz","LICENSE")
NATIVE_FILES=("manifest.json","weights.safetensors")


def _names(materials):
    names=set()
    for r in materials:
        groups=[(r["root"],NATIVE_FILES)] if r["kind"]=="graph" else [
            (r["root"],WSP_FILES),(r["bridge_root"],NATIVE_FILES)]
        for root,files in groups:
            for name in files:names.add("material/"+root+"/"+name)
    return names


def _snapshot(db,path):
    pages=db.execute("PRAGMA page_count").fetchone()[0]
    size=db.execute("PRAGMA page_size").fetchone()[0]
    require(pages*size<=MAX_BYTES,"serial portable database bound")
    with closing(sqlite3.connect(path)) as dst:db.backup(dst)
    require(path.stat().st_size<=MAX_BYTES,"serial portable database bound")


def _metadata(pop,source,audit,session,checkpoint_sha256,cases,oracle_id,root):
    for h in (pop,source,audit):_idle(h)
    hosts=[pop,source,audit];paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(len({id(h.db) for h in hosts})==3 and len(set(p for p in paths if p))==sum(bool(p) for p in paths),
        "serial portable distinct stores")
    cp=_get(pop,session,checkpoint_sha256);chain=history(pop.db,session);expansion,_=_event(pop.db,session,chain)
    state=residency_snapshot(pop.db,session,chain)
    require(cp["contract"]==CHECKPOINT and cp["session"]==session and cp["state"]==state and
        state["revision"]==1 and len(state["archived"])==1,"serial portable checkpoint")
    event=json.loads(pop.db.execute("SELECT event FROM social_selection_events_v1 WHERE session=? AND revision=1",(session,)).fetchone()[0])
    row=pop.db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",(session,event["report_id"])).fetchone()
    require(row is not None,"serial portable authorization missing")
    report=json.loads(row[0]);owner=state["archived"][0]
    require(_hash(report)==event["report_id"]==cp["authorization_sha256"] and report["contract"]==ARCHIVE
        and report["owner"]==owner and _archive_boundary(pop.db,session,chain,expansion,report,state)==cp["boundary"],
        "serial portable stale checkpoint/authorization")
    proof=_get(pop,session,expansion["proof"]);materials=proof["materials"]
    require(_hash(materials)==report["material_sha256"]==cp["material_sha256"],"serial portable materials")
    validate_material(root,materials,receiver_count=3)
    for material in materials:
        if material["kind"]=="receiver":
            archived_descriptor(root,material)
        else:
            g=_path(root,material["root"]);manifest=_path(g,"manifest.json");weights=_path(g,"weights.safetensors")
            require(manifest.is_file() and manifest.stat().st_size<=32768 and weights.is_file()
                and weights.stat().st_size<=MAX_BYTES,"serial portable graph file bounds")
            raw=json.loads(manifest.read_text(encoding="utf-8"));m=raw["manifest"]
            require(set(raw)=={"manifest","sha256"} and raw["sha256"]==material["material_sha256"]==_hash(m)
                and m["contract"] in ("direct-recurrent-reachability-v1","trained-recurrent-local-gates-v1")
                and weights.stat().st_size==m["file_bytes"] and digest(weights)==m["weights_sha256"],
                "serial portable graph material pin")
    evidence=read_serial_selection_evidence(source,audit,session,report["evidence_sha256"],cases,
        dataset_sha256=report["dataset_sha256"],oracle_id=oracle_id)
    require(history(source.db,session)==chain and _get(source,session,expansion["proof"])==proof
        and evidence["source"]==report["source"] and evidence["records_sha256"]==report["records_sha256"]
        and evidence["owners"][owner]==report["owner_decision"]
        and evidence["exclusive_archive_sets"]==report["exclusive_archive_sets"],
        "serial portable original selection proof")
    return {"contract":CONTRACT,"session":session,"checkpoint_sha256":checkpoint_sha256,
        "authorization_sha256":cp["authorization_sha256"],"state":state,"boundary":cp["boundary"],
        "materials":materials,"dataset_sha256":report["dataset_sha256"],"evidence_oracle_id":oracle_id,
        "oracle_id":report["oracle_id"],"verifier_sha256":report["verifier_sha256"],
        "weight_budget_bytes":cp["weight_budget_bytes"]}


def seal_archive_bundle(pop,session,checkpoint_sha256,output,*,source,audit,cases,evidence_oracle_id,material_root):
    """Create one immutable transport file with all exact material/evidence members."""
    identifier(session);root=_root(material_root);out=Path(output)
    require(not out.exists() and not out.is_symlink(),"serial portable output exists")
    meta=_metadata(pop,source,audit,session,checkpoint_sha256,cases,evidence_oracle_id,root)
    data=[{"family":c["family"],"payload":list(c["payload"])} for c in cases]
    require(_hash(data)==meta["dataset_sha256"],"serial portable cohort")
    raw=(json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
    names=_names(meta["materials"]);members={COHORT:raw}
    with tempfile.TemporaryDirectory(prefix="serial-portable-") as tmp:
        temp=Path(tmp)
        for h,name in zip((pop,source,audit),DBS):_snapshot(h.db,temp/name)
        sizes=sum((temp/n).stat().st_size for n in DBS)+len(raw)
        files={n:_path(root,n.removeprefix("material/")) for n in names}
        require(all(p.is_file() for p in files.values()) and sizes+sum(p.stat().st_size for p in files.values())<=MAX_BYTES,
            "serial portable member bound")
        # Validate the actual backed-up copies, not just the original live stores.
        copies=[]
        try:
            for n in DBS:copies.append(Cooperation(temp/n))
            require(_metadata(*copies,session,checkpoint_sha256,cases,evidence_oracle_id,root)==meta,
                "serial portable copied proof")
        finally:
            for h in copies:h.close()
        for n in DBS:members[n]=(temp/n).read_bytes()
        for name,path in sorted(files.items()):members[name]=path.read_bytes()
        require(_metadata(pop,source,audit,session,checkpoint_sha256,cases,evidence_oracle_id,root)==meta
            and all(path.read_bytes()==members[n] for n,path in files.items()),"serial portable source changed")
        return {"sha256":write_checkpoint(out,members,meta),"metadata":meta}


def _unpack_bundle(path,expected_sha256):
    manifest,files=read_checkpoint(path,expected_sha256=expected_sha256)
    m=manifest["metadata"]
    require(m["contract"]==CONTRACT and set(files)==set(DBS)|{COHORT}|_names(m["materials"]),
        "serial portable exact members")
    identifier(m["session"]);data=json.loads(files[COHORT])
    require(type(data) is list and 8<=len(data)<=128 and
        all(type(r) is dict and set(r)=={"family","payload"} and type(r["payload"]) is list for r in data)
        and _hash(data)==m["dataset_sha256"],"serial portable cohort integrity")
    return m,files,data


def stage_archive_bundle(path,expected_sha256,output,*,oracle_factory):
    """Verify external ZIP pin and actual evidence; publish a separate runtime copy.

    No native construction. Caller owns the new directory. No executable
    oracle content from the archive is trusted or executed.
    """
    require(callable(oracle_factory),"serial portable host oracle")
    out=Path(output).absolute()
    require(not out.exists() and not out.is_symlink(),"serial portable runtime exists")
    try:
        m,files,data=_unpack_bundle(path,expected_sha256)
        cases=[{**r,"oracle":oracle_factory(tuple(r["payload"]))} for r in data]
        require(all(callable(r["oracle"]) for r in cases),"serial portable host oracle")
        out.parent.mkdir(parents=True,exist_ok=True)
        stage=Path(tempfile.mkdtemp(prefix=".serial-portable-",dir=out.parent))
        try:
            for name,raw in files.items():
                dest=stage/name;dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open("xb") as f:f.write(raw)
            hosts=[]
            try:
                for n in DBS:hosts.append(Cooperation(stage/n))
                require(_metadata(*hosts,m["session"],m["checkpoint_sha256"],cases,m["evidence_oracle_id"],
                    (stage/"material").resolve())==m,"serial portable staged proof mismatch")
            finally:
                for h in hosts:h.close()
            require(not out.exists(),"serial portable runtime exists")
            stage.rename(out)
            return m
        finally:
            if stage.exists():shutil.rmtree(stage)
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError,sqlite3.Error) as e:
        raise ContractError("serial portable schema/material") from e


def restore_portable_archive(path,expected_sha256,output,*,oracle_factory,oracle_id,verifier_sha256,weight_budget_bytes):
    """Stage then use ordinary dev190 retained-only restore. Caller closes app.cooperation."""
    m=stage_archive_bundle(path,expected_sha256,output,oracle_factory=oracle_factory)
    root=Path(output).resolve();data=json.loads((root/COHORT).read_text(encoding="utf-8"))
    cases=[{**r,"oracle":oracle_factory(tuple(r["payload"]))} for r in data]
    pop,source,audit=[Cooperation(root/n) for n in DBS]
    try:
        return restore_archived(pop,m["session"],m["checkpoint_sha256"],source=source,audit=audit,cases=cases,
            evidence_oracle_id=m["evidence_oracle_id"],material_root=root/"material",
            weight_budget_bytes=weight_budget_bytes,oracle_id=oracle_id,verifier_sha256=verifier_sha256)
    except BaseException:pop.close();raise
    finally:source.close();audit.close()
