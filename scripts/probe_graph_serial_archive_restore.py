"""Actual dev189 archive cold restart using independent frozen evidence."""
import argparse,json,random,shutil
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _get
from vibeweights.social_revisions import history
from vibeweights.managed_expanded_serial import _event
from vibeweights.social_serial_context import ArchivedContextWspPeer
from vibeweights.serial_archive_restore import restore_archived
from vibeweights import managed_serial_application as managed
from vibeweights import serial_archive_restore as restore_module
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,COHORT,oracle_for,refusal,dbpin,require
from probe_graph_serial_archive import PRIOR,VERIFIER,metric

ARCHIVE_DATA="378113fb9a6f4448f2fcef5dac8e17094c542bee0b7b82468ff26acc010de4aa"
ARCHIVE_RECORDS="4aab8090c5c5e4ee4edbc3fdf97e97d7e70dcb681646d37212dbc936da119ac7"
PINS={"paired-redundant":{"a":"415debb759b8b465ea2bf2099261cd907515785b9ac31acbe1ab621b7d6fe152",
                          "b":"483b504a2a581514989b79634ada71f1681851a3e0a87974ce474d529c1f2139"},
      "swapped-redundant":{"a":"2df53a78f2e9aeb43eec741cbaa0a18c05006e8a0a8d094815d19c30f6a2d9e5",
                           "b":"1a0245234be059b51f4e3989dbe6c75e723a62c0ac768ed5707ff9544921433c"}}


def fixture(old,sel,arc):
    prior,seen0=previous_fixtures(return_seen=True);require(_hash(prior)==PRIOR and len(seen0)==6954,"restore historical exclusion")
    seen=set(seen0)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"restore dev186 overlap");seen.add(sig)
    for rows in (sel,arc):
        for r in rows:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"restore prior overlap");seen.add(sig)
    require(len(seen)==7274,"restore exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=190101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,190000+i],"expected":None} for i in range(8))
    random.Random(190102).shuffle(data);require(len(data)==40,"restore fresh cohort")
    return data


def retained_constructor_match(root,retained,archived,receivers,bridges,owners):
    rows=[r for r in retained if r["kind"]=="receiver"]
    return (len(receivers)==len(bridges)==len(owners)==len(rows)==2
        and [k for k,_,_ in owners]==[r["id"] for r in rows] and archived not in [k for k,_,_ in owners]
        and len({id(w) for _,w in receivers})==len({id(b) for _,b in bridges})==2
        and all(w is rw and b is rb and wp==(root/r["root"]).resolve() and bp==(root/r["bridge_root"]).resolve()
            for r,(wp,rw),(bp,rb),(_,w,b) in zip(rows,receivers,bridges,owners)))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--selection",type=Path,required=True);p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";admission=(a.source/"serial-admission").resolve();selection=a.selection
    old=json.loads((learning/"fixtures.json").read_text());oldpins=json.loads((learning/"records.json").read_text())
    sel=json.loads((selection/"fixtures.json").read_text());selpins=json.loads((selection/"records.json").read_text())
    arc=json.loads((a.archive/"fixtures.json").read_text());arcpins=json.loads((a.archive/"records.json").read_text())
    ar=json.loads((a.archive/"report.json").read_text())
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(sel)==DATA and _hash(selpins)==RECORDS
        and _hash(arc)==ARCHIVE_DATA and _hash(arcpins)==ARCHIVE_RECORDS and ar["archive_pass"],"restore exact upstream artifacts")
    cases=[]
    for row in sel:
        v,x=oracle_for(row["payload"]);require(x==row["expected"],"restore independent selection label")
        cases.append({"family":row["family"],"payload":row["payload"],"oracle":v})
    data=fixture(old,sel,arc);_write(root/"fixtures.json",data);print("restore fresh cohort",_hash(data),flush=True)
    results={};records={};gates={}
    for session,owners in PINS.items():
        live=Cooperation(learning/f"{session}-inactive.sqlite");audit=Cooperation(selection/f"{session}-inactive.sqlite")
        wrong=Cooperation(learning/f"{session}-empty.sqlite")
        srcpins=(dbpin(live),dbpin(audit),dbpin(wrong))
        try:
            chain=history(live.db,session);expansion,_=_event(live.db,session,chain)
            materials=_get(live,session,expansion["proof"])["materials"]
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("restore",key,flush=True)
                require(ar["results"][session]["owners"][owner]["checkpoint"]==pin,"restore exact checkpoint pin")
                original=Cooperation(a.archive/f"{key}.sqlite");db=Cooperation(root/f"{key}.sqlite")
                app=None;restored=None
                try:
                    original.db.backup(db.db);before=dbpin(db);origpin=dbpin(original)
                    chosen=next(r for r in materials if r["id"]==owner)
                    retained=[r for r in materials if r["id"]!=owner];cap=sum(r["bytes"] for r in retained)
                    opts={"source":live,"audit":audit,"cases":cases,"evidence_oracle_id":"selection187",
                        "material_root":admission,"weight_budget_bytes":cap,"oracle_id":"archive189","verifier_sha256":VERIFIER}
                    def run(checkpoint=pin,**kw):return restore_archived(db,session,checkpoint,**{**opts,**kw})
                    with patch.object(restore_module,"_construct",side_effect=AssertionError("construction before preflight")):
                        cg={"cap_refused":refusal(lambda:run(weight_budget_bytes=cap-1),"retained cap"),
                            "verifier_refused":refusal(lambda:run(verifier_sha256="0"*64),"authorization/verifier"),
                            "wrong_source_refused":refusal(lambda:run(source=wrong),"stale source"),
                            "wrong_cohort_refused":refusal(lambda:run(cases=list(reversed(cases))),"independent cohort")}
                        corrupt=root/f"{key}-material"
                        shutil.copytree(admission,corrupt)
                        try:
                            file=corrupt/chosen["bridge_root"]/"weights.safetensors"
                            raw=bytearray(file.read_bytes());raw[-1]^=1;file.write_bytes(raw)
                            cg["archived_file_refused"]=refusal(lambda:run(material_root=corrupt),"archived bridge pin")
                        finally:shutil.rmtree(corrupt)
                    require(dbpin(db)==before,"restore preflight no writes")
                    # Redundant peers may share immutable file paths, but never tensor instances.
                    # Count exact constructors AND receiver peer identities; path absence alone is invalid.
                    graph_paths=[];receiver_paths=[];bridge_paths=[];receiver_owners=[]
                    G,W,B=managed.GraphNativeCore,managed.LoopedParityCore,managed.Stitch
                    P=managed.ContextWspPeer.__init__
                    def graph(path,*args,**kw):graph_paths.append(Path(path).resolve());return G(path,*args,**kw)
                    def receiver(path,*args,**kw):
                        result=W(path,*args,**kw);receiver_paths.append((Path(path).resolve(),result));return result
                    def bridge(path,*args,**kw):
                        result=B(path,*args,**kw);bridge_paths.append((Path(path).resolve(),result));return result
                    def peer(self,id,receiver,bridge):
                        P(self,id,receiver,bridge);receiver_owners.append((id,receiver,bridge))
                    with patch.object(managed,"GraphNativeCore",graph),patch.object(managed,"LoopedParityCore",receiver),patch.object(managed,"Stitch",bridge),patch.object(managed.ContextWspPeer,"__init__",peer):
                        app=run()
                    require(graph_paths==[(admission/r["root"]).resolve() for r in retained if r["kind"]=="graph"]
                        and retained_constructor_match(admission,retained,owner,receiver_paths,bridge_paths,receiver_owners),
                        "restore retained-only constructors")
                    require(all(app.pop.cores[k].receiver is w and app.pop.cores[k].bridge is b for k,w,b in receiver_owners),
                        "restore constructed instance binding")
                    resource=app.resources()
                    require(type(app.pop.cores[owner]) is ArchivedContextWspPeer and resource["resident_bytes"]==cap
                        and resource["owners"][owner]==0 and app.checkpoint()==pin and dbpin(db)==before,"restore exact read-only restart")
                    cg["exact_cold_construction"]=True;cg["original_checkpoint"]=True
                    oldrec=app.replay("practice-0");require(oldrec["receipt_sha256"]==live.db.execute(
                        "SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode='practice-0'",(session,)).fetchone()[0],
                        "restore old replay")
                    recent=app.replay("archive189-0");require(recent["receipt_sha256"]==arcpins[session][owner][0]["receipt_sha256"],"restore archive replay")
                    cg["historical_replay"]=True
                    rows=[]
                    for i,row in enumerate(data):
                        v,_=oracle_for(row["payload"]);out=app.run(f"restore190-{i}",row["payload"],v,seed=i)
                        rr=out["receipt"];require(owner not in rr["members"] and not rr.get("selection_exclusions")
                            and app.resources()["owners"][owner]==0,"restore natural retained eligibility")
                        rows.append({**metric(rr,row),"receipt_sha256":out["receipt_sha256"]})
                    cg["fresh_retention"]=all(x["correct"] for x in rows)
                    cg["fresh_work"]=sum(x["native_forwards"] for x in rows)==128 and sum(x["owner_steps"] for x in rows)==128
                    newpin=app.checkpoint();require(newpin!=pin,"restore advanced checkpoint")
                    cg["release"]=app.release()["resident_bytes"]==0
                    with patch.object(restore_module,"_construct",side_effect=AssertionError("stale construction")):
                        cg["stale_checkpoint_refused"]=refusal(lambda:run(),"stale checkpoint")
                    restored=run(newpin);cg["second_restart"]=restored.checkpoint()==newpin and restored.resources()["resident_bytes"]==cap
                    cg["fresh_replay"]=restored.replay("restore190-0")["receipt_sha256"]==rows[0]["receipt_sha256"]
                    cg["second_release"]=restored.release()["resident_bytes"]==0
                    cg["sources_immutable"]=origpin==dbpin(original) and srcpins==(dbpin(live),dbpin(audit),dbpin(wrong))
                    results[key]={"checkpoint":newpin,"prior_checkpoint":pin,"resources":resource,
                        "correct":sum(x["correct"] for x in rows),"native_forwards":sum(x["native_forwards"] for x in rows),
                        "owner_steps":sum(x["owner_steps"] for x in rows),"constructed":{"graph":len(graph_paths),"receiver":len(receiver_paths),"bridge":len(bridge_paths)}}
                    records[key]=rows;gates[key]=cg
                finally:
                    if app is not None and not app.closed:app.release()
                    if restored is not None and not restored.closed:restored.release()
                    db.close();original.close()
        finally:wrong.close();audit.close();live.close()
    out={"status":"COMPLETED","contract":"serial-archive-restore-probe-v1","prior":7274,"new_graphs":32,"cases":40,
        "sources":4,"episodes":160,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"restore_pass":all(all(g.values()) for g in gates.values()),
        "scope":"cold restart with retained-only native tensors, frozen natural continuation, no reactivation or physical GPU/UMA claim"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
