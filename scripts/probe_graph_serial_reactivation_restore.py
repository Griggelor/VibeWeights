"""Actual cold restart after the four measured dev192 productive transitions."""
import argparse,json,random,shutil
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _get
from vibeweights.managed_expanded_serial import _event
from vibeweights.social_revisions import history
from vibeweights.social_serial_context import ContextWspPeer
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_reactivation_restore import restore_reactivated
from vibeweights import serial_reactivation_restore as restore_module
from vibeweights import managed_serial_application as managed
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,oracle_for,refusal,dbpin,require
from probe_graph_serial_archive import PRIOR,VERIFIER,metric
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS
from probe_graph_serial_reactivation_utility import PINS as ARCHIVED_PINS,RESTORE_DATA,RESTORE_RECORDS,cases_for
from probe_graph_serial_productive_reactivation import UTILITY_DATA,UTILITY_RECORDS,UTILITY_PINS

ACTIVE_DATA="a497c89b2d54517c639c02ad7d99696e7830346a0f0212202c694f080d556dc6"
ACTIVE_RECORDS="9904bae8bdc6bc14e26073eda5e64242fbc8de235c15d5670226d60a7be15050"
PINS={"paired-redundant":{"a":"47319259a1a90261e49d7d9727d0da52c70ac64bd506b7e51448207765d74468",
                          "b":"64f7add7a684cc04eca2a61a1c77540ec3ddd0ffe738313fd6c24c279cc97d3d"},
      "swapped-redundant":{"a":"93ab48a351e9c5259ff104fa456f9e4d74b92cd57008ba90643406590bae9908",
                           "b":"0d353dd32e2f73b6f57b5e0dcc81b7778e5513c14785c995da4cb8830ce3a243"}}
AUTH={
 "paired-redundant-archive-a":"bad5061c11d20b22f935038d6a65bd1f796e2e9ce731dc7023318ea381734c28",
 "paired-redundant-archive-b":"49b6f4a76ec7336fe7dd1cceb03faacdc3be1871f2d60bbe1fbfb34e46b538d4",
 "swapped-redundant-archive-a":"94a08b5295abbf599bf6ba9c8a8413db34152b4504cb08113c826b913d3cc74e",
 "swapped-redundant-archive-b":"935bde8fcec04d79e6f107e55e4d6cf937705eb5cd8381978735ade7e00991d5"}
READBACK={
 "paired-redundant-archive-a":"b5f1955991790814bc3a9ef755669e69ecb8671c508217853bdf2982330defe3",
 "paired-redundant-archive-b":"88138ebb6801733eea0670edbb72d9adc135c24917b9232a2af3ac40e8d824b2",
 "swapped-redundant-archive-a":"6caeb38c619dc8e8b56aa5507ca90b95b81bca88a6300a936ca9094c34f76ec8",
 "swapped-redundant-archive-b":"264261176ba197828ea4c61ebfe98563be8bd147b6c3c6ec34dfea00fad05fa0"}


def fixture(old,sel,arc,restored,utility,activated):
    p,prior=previous_fixtures(return_seen=True);require(_hash(p)==PRIOR and len(prior)==6954,"reactivated restore historical exclusion")
    seen=set(prior)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"reactivated restore dev186 overlap");seen.add(sig)
    for rows in (sel,arc,restored,utility,activated):
        for r in rows:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"reactivated restore prior overlap");seen.add(sig)
    require(len(seen)==7370,"reactivated restore exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=193101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,193000+i],"expected":None} for i in range(8))
    random.Random(193102).shuffle(data);require(len(data)==40,"reactivated restore fresh cohort")
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","selection","archive","restored","reactivation","activated","output"):
        p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";material=(a.source/"serial-admission").resolve()
    def load(directory,name):return json.loads((directory/name).read_text())
    old=load(learning,"fixtures.json");oldpins=load(learning,"records.json")
    sel=load(a.selection,"fixtures.json");selpins=load(a.selection,"records.json")
    arc=load(a.archive,"fixtures.json");arcpins=load(a.archive,"records.json")
    restored=load(a.restored,"fixtures.json");rpins=load(a.restored,"records.json")
    utility=load(a.reactivation,"fixtures.json");upins=load(a.reactivation,"records.json")
    active=load(a.activated,"fixtures.json");apins=load(a.activated,"records.json")
    ar=load(a.activated,"report.json")
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(sel)==DATA and _hash(selpins)==RECORDS
        and _hash(arc)==ARCHIVE_DATA and _hash(arcpins)==ARCHIVE_RECORDS and _hash(restored)==RESTORE_DATA
        and _hash(rpins)==RESTORE_RECORDS and _hash(utility)==UTILITY_DATA and _hash(upins)==UTILITY_RECORDS
        and _hash(active)==ACTIVE_DATA and _hash(apins)==ACTIVE_RECORDS and ar["productive_reactivation_pass"]
        and ar["records_sha256"]==ACTIVE_RECORDS,"reactivated restore exact actual upstream evidence")
    data=fixture(old,sel,arc,restored,utility,active);_write(root/"fixtures.json",data)
    print("reactivated restore fresh cohort",_hash(data),flush=True)
    cases=cases_for(utility);selection_cases=cases_for(sel);results={};records={};gates={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");sa=Cooperation(a.selection/f"{session}-inactive.sqlite")
        try:
            chain=history(source.db,session);expansion,_=_event(source.db,session,chain)
            materials=_get(source,session,expansion["proof"])["materials"];full=sum(r["bytes"] for r in materials)
            graph=next(r["id"] for r in materials if r["kind"]=="graph")
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("reactivated restore",key,flush=True)
                prev=ar["results"][key];require(prev["checkpoint"]==pin and prev["authorization_sha256"]==AUTH[key]
                    and prev["readback_sha256"]==READBACK[key],"reactivated restore exact checkpoint and authority")
                original=Cooperation(a.activated/f"{key}.sqlite");arch=Cooperation(a.restored/f"{key}.sqlite")
                aa=Cooperation(a.reactivation/f"{key}-retained.sqlite");fa=Cooperation(a.reactivation/f"{key}-full.sqlite")
                live=Cooperation(root/f"{key}.sqlite");original.db.backup(live.db);app=None;again=None
                try:
                    upstream=(original,arch,source,sa,aa,fa);srcpins=tuple(dbpin(h) for h in upstream);initial=dbpin(live)
                    opts={"archived_source":arch,"source":source,"selection_audit":sa,"archive_audit":aa,"full_audit":fa,
                        "utility_cases":cases,"selection_cases":selection_cases,"evidence_oracle_id":"selection187",
                        "utility_oracle_id":"reactivation191","material_root":material,"weight_budget_bytes":full,
                        "oracle_id":"reactivation192","verifier_sha256":VERIFIER,"policy_sha256":_hash(prev["policy"]),
                        "readback_sha256":READBACK[key]}
                    def run(checkpoint=pin,**kw):return restore_reactivated(live,session,checkpoint,**{**opts,**kw})
                    with patch.object(restore_module,"_construct",side_effect=AssertionError("allocation before restore proof")):
                        cg={"cap_refused":refusal(lambda:run(weight_budget_bytes=full-1),"full cap"),
                            "archived_checkpoint_refused":refusal(lambda:run(ARCHIVED_PINS[session][owner]),"checkpoint identity"),
                            "wrong_policy_refused":refusal(lambda:run(policy_sha256="0"*64),"external authority pins"),
                            "wrong_readback_refused":refusal(lambda:run(readback_sha256="0"*64),"external authority pins"),
                            "wrong_verifier_refused":refusal(lambda:run(verifier_sha256="0"*64),"external authority pins"),
                            "wrong_cohort_refused":refusal(lambda:run(utility_cases=list(reversed(cases))),"independent cohort")}
                        corrupt=root/f"{key}-material";shutil.copytree(material,corrupt)
                        try:
                            chosen=next(r for r in materials if r["id"]==owner)
                            file=corrupt/chosen["bridge_root"]/"weights.safetensors"
                            raw=bytearray(file.read_bytes());raw[-1]^=1;file.write_bytes(raw)
                            cg["material_refused"]=refusal(lambda:run(material_root=corrupt),"archived bridge pin")
                        finally:shutil.rmtree(corrupt)
                    require(dbpin(live)==initial,"reactivated restore rejected preflight unchanged")
                    gp=[];ws=[];bs=[];os=[]
                    G,W,B=managed.GraphNativeCore,managed.LoopedParityCore,managed.Stitch
                    P=managed.ContextWspPeer.__init__
                    def graph_ctor(path,*args,**kw):gp.append(Path(path).resolve());return G(path,*args,**kw)
                    def receiver(path,*args,**kw):
                        x=W(path,*args,**kw);ws.append((Path(path).resolve(),x));return x
                    def bridge(path,*args,**kw):
                        x=B(path,*args,**kw);bs.append((Path(path).resolve(),x));return x
                    def peer(self,id,receiver,bridge):
                        P(self,id,receiver,bridge);os.append((id,receiver,bridge))
                    with patch.object(managed,"GraphNativeCore",graph_ctor),patch.object(managed,"LoopedParityCore",receiver),patch.object(managed,"Stitch",bridge),patch.object(managed.ContextWspPeer,"__init__",peer):
                        app=run()
                    rr=[r for r in materials if r["kind"]=="receiver"]
                    cg["exact_full_construction"]=(gp==[(material/r["root"]).resolve() for r in materials if r["kind"]=="graph"]
                        and len(ws)==len(bs)==len(os)==3 and len({id(w) for _,w in ws})==len({id(b) for _,b in bs})==3
                        and [k for k,_,_ in os]==[r["id"] for r in rr]
                        and all(w is rw and b is rb and wp==(material/r["root"]).resolve() and bp==(material/r["bridge_root"]).resolve()
                            and app.pop.cores[k].receiver is w and app.pop.cores[k].bridge is b
                            for r,(wp,rw),(bp,rb),(k,w,b) in zip(rr,ws,bs,os)))
                    resource=app.resources()
                    cg["full_residency"]=resource["resident_bytes"]==full and resource["owners"]==prev["resources"]["owners"]
                    cg["exact_original_checkpoint"]=app.checkpoint()==pin and dbpin(live)==initial and app.state==prev["state"]
                    saved={}
                    for ep in ("practice-0","archive189-0","restore190-0","reactivated192-0"):
                        got=app.replay(ep);orig=original.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,ep)).fetchone()
                        require(got["receipt_sha256"]==orig[0],"reactivated restore historical replay");saved[ep]=got
                    cg["all_historical_replay"]=True
                    rows=[]
                    for i,row in enumerate(data):
                        v,_=oracle_for(row["payload"]);out=app.run(f"reactivated-restore193-{i}",row["payload"],v,seed=i);r=out["receipt"]
                        require(r.get("residency")==app.state and not r["updates"] and not r["shot_ids"] and not r.get("selection_exclusions"),
                            "reactivated restore natural receipt")
                        pair=any(x["members"]==sorted([owner,graph]) and x["assessment"]["verified"] for x in r["serial_causal"]["attempts"])
                        rows.append({**metric(r,row),"owner_pair":pair,"receipt_sha256":out["receipt_sha256"]})
                    cg["fresh_retention"]=all(x["correct"] for x in rows)
                    cg["natural_owner_pair"]=sum(x["owner_pair"] for x in rows)==16
                    cg["full_work"]=sum(x["native_forwards"] for x in rows)==224 and sum(x["owner_steps"] for x in rows)==256
                    newpin=app.checkpoint();cg["advanced_checkpoint"]=newpin!=pin
                    cg["release"]=app.release()["resident_bytes"]==0
                    with patch.object(restore_module,"_construct",side_effect=AssertionError("stale restore allocation")):
                        cg["stale_checkpoint_refused"]=refusal(run,"stale checkpoint")
                    again=run(newpin);cg["second_restart"]=again.checkpoint()==newpin and again.resources()["resident_bytes"]==full
                    cg["second_replay"]=again.replay("reactivated-restore193-0")["receipt_sha256"]==rows[0]["receipt_sha256"] and all(again.replay(ep)==v for ep,v in saved.items())
                    cg["second_release"]=again.release()["resident_bytes"]==0
                    cg["source_immutable"]=srcpins==tuple(dbpin(h) for h in upstream)
                    results[key]={"checkpoint":newpin,"prior_checkpoint":pin,"state":prev["state"],"resources":resource,
                        "correct":sum(x["correct"] for x in rows),"owner_pairs":sum(x["owner_pair"] for x in rows),
                        "native_forwards":sum(x["native_forwards"] for x in rows),"owner_steps":sum(x["owner_steps"] for x in rows)}
                    records[key]=rows;gates[key]=cg
                finally:
                    if app is not None and not app.closed:app.release()
                    if again is not None and not again.closed:again.release()
                    live.close();fa.close();aa.close();arch.close();original.close()
        finally:sa.close();source.close()
    out={"status":"COMPLETED","contract":"serial-reactivated-restore-probe-v1","prior":7370,"new_graphs":32,"sources":4,
        "cases":40,"episodes":160,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"reactivated_restore_pass":all(all(g.values()) for g in gates.values()),
        "scope":"cold restart after actual explicit reactivation, frozen natural continuation; no new residency event or GPU/UMA claim"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
