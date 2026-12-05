"""Actual single reactivation from exact archived checkpoints and verified utility."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _get
from vibeweights.managed_expanded_serial import _event
from vibeweights.social_revisions import history
from vibeweights.social_selection import residency_snapshot
from vibeweights.social_serial_context import impulse,ContextWspPeer
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_archive_restore import restore_archived
from vibeweights.serial_reactivation import authorize_reactivation,POLICY
from vibeweights import serial_reactivation as activation
from vibeweights import managed_serial_application as managed
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,oracle_for,refusal,dbpin,require
from probe_graph_serial_archive import PRIOR,VERIFIER,metric
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS,PINS as OLD_PINS
from probe_graph_serial_reactivation_utility import PINS,RESTORE_DATA,RESTORE_RECORDS,cases_for

UTILITY_DATA="773075429b5036ad09c768fd6aa044d19b5dcf534fa3a29fccefe9427a178c2f"
UTILITY_RECORDS="ff0931846eeabe696c86614cc173437504818070b7ae9598887a6dac6b713f0c"
COHORT="5979d33a27b1113a6e18011a839f2dfb2012bb57d170e9d8f8bbb3a7b60b95b7"
UTILITY_PINS={
    "paired-redundant-archive-a":"3f9047acec54a1f5bc61a8f7b5d0847ffa7e1751698c701d5e71612019d330b0",
    "paired-redundant-archive-b":"4d4f462514f08cffadc85c8d3e84a7ebff29ac400fbc0de6e77c30e7ba992e1c",
    "swapped-redundant-archive-a":"d399f74201fd771feab502a4f0b86cee52a1a9e9c625a003a6de1ffc8f5f57b6",
    "swapped-redundant-archive-b":"ed2640be1728a5d5f740053e0302b44363c741a02018920ef82fb19016e57d2e"}


def fixture(old,sel,arc,restored,utility):
    p,prior=previous_fixtures(return_seen=True);require(_hash(p)==PRIOR and len(prior)==6954,"activation historical exclusion")
    seen=set(prior)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"activation dev186 overlap");seen.add(sig)
    for rows in (sel,arc,restored,utility):
        for r in rows:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"activation prior overlap");seen.add(sig)
    require(len(seen)==7338,"activation exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=192101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,192000+i],"expected":None} for i in range(8))
    random.Random(192102).shuffle(data);require(len(data)==40,"activation fresh cohort")
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","selection","archive","restored","reactivation","readback","output"):
        p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--readback-report-sha256",required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";material=(a.source/"serial-admission").resolve()
    def load(directory,name):return json.loads((directory/name).read_text())
    old=load(learning,"fixtures.json");oldpins=load(learning,"records.json")
    sel=load(a.selection,"fixtures.json");selpins=load(a.selection,"records.json")
    arc=load(a.archive,"fixtures.json");arcpins=load(a.archive,"records.json")
    restored=load(a.restored,"fixtures.json");rpins=load(a.restored,"records.json")
    utility=load(a.reactivation,"fixtures.json");upins=load(a.reactivation,"records.json")
    ur=load(a.reactivation,"report.json");rb=load(a.readback,"report.json")
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(sel)==DATA and _hash(selpins)==RECORDS
        and _hash(arc)==ARCHIVE_DATA and _hash(arcpins)==ARCHIVE_RECORDS and _hash(restored)==RESTORE_DATA
        and _hash(rpins)==RESTORE_RECORDS and _hash(utility)==UTILITY_DATA and _hash(upins)==UTILITY_RECORDS
        and ur["reactivation_utility_pass"] and ur["records_sha256"]==UTILITY_RECORDS
        and _hash(rb)==a.readback_report_sha256 and rb["readback_pass"] and rb["source_records_sha256"]==UTILITY_RECORDS
        and rb["dataset_sha256"]==COHORT and rb["revalidated_episodes"]==640 and rb["new_native_episodes"]==0,
        "activation exact positive actual evidence")
    data=fixture(old,sel,arc,restored,utility);_write(root/"fixtures.json",data);print("activation fresh cohort",_hash(data),flush=True)
    selection_cases=cases_for(sel);cases=cases_for(utility);results={};records={};gates={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");sa=Cooperation(a.selection/f"{session}-inactive.sqlite")
        try:
            chain=history(source.db,session);expansion,_=_event(source.db,session,chain)
            materials=_get(source,session,expansion["proof"])["materials"];full=sum(r["bytes"] for r in materials)
            graph=next(r["id"] for r in materials if r["kind"]=="graph")
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("activation",key,flush=True)
                evidence=rb["results"][key];upin=UTILITY_PINS[key];readpin=_hash(evidence)
                require(evidence["report_sha256"]==ur["results"][key]["sha256"]==upin
                    and evidence["checkpoint_sha256"]==pin and evidence["conditional_resilience_pass"]
                    and not evidence["reactivation_authorized"],"activation exact owner proof")
                original=Cooperation(a.restored/f"{key}.sqlite")
                aa=Cooperation(a.reactivation/f"{key}-retained.sqlite");fa=Cooperation(a.reactivation/f"{key}-full.sqlite")
                live=Cooperation(root/f"{key}.sqlite");original.db.backup(live.db);arch=None;app=None
                try:
                    upstream=(original,source,sa,aa,fa);srcpins=tuple(dbpin(h) for h in upstream);initial=dbpin(live)
                    chosen=next(r for r in materials if r["id"]==owner);retained=full-chosen["bytes"]
                    arch=restore_archived(live,session,pin,source=source,audit=sa,cases=selection_cases,
                        evidence_oracle_id="selection187",material_root=material,weight_budget_bytes=retained,
                        oracle_id="archive189",verifier_sha256=VERIFIER)
                    require(arch.checkpoint()==pin and dbpin(live)==initial,"activation source exact")
                    saved={ep:arch.replay(ep) for ep in ("practice-0","archive189-0","restore190-0")}
                    peers={k:v for k,v in arch.pop.cores.items() if k!=owner}
                    # Explicit experimental host policy: reserve redundancy, not a claim of real outage.
                    host={"contract":"reference-availability-reserve-experiment-v1","owner":owner,
                        "unavailable_owner":evidence["unavailable"],"checkpoint":pin,"readback":readpin,
                        "scope":"authorized CPU reference reserve, no real-world outage assertion"}
                    policy={"contract":POLICY,"owner":owner,"unavailable_owner":evidence["unavailable"],
                        "reason":"reserve-for-partner-unavailability","max_additional_owned_bytes":197920,
                        "max_normal_extra_forwards":96,"max_normal_extra_steps":128,"host_policy_sha256":_hash(host)}
                    opts={"checkpoint_sha256":pin,"dataset_sha256":COHORT,"selection_cases":selection_cases,
                        "evidence_oracle_id":"selection187","utility_oracle_id":"reactivation191","readback_sha256":readpin,
                        "material_root":material,"weight_budget_bytes":full,"availability_policy":policy,"policy_sha256":_hash(policy),
                        "oracle_id":"reactivation192","verifier_sha256":VERIFIER}
                    def run(**kw):return authorize_reactivation(arch,source,sa,aa,fa,upin,cases,**{**opts,**kw})
                    with patch.object(activation,"_construct_receiver",side_effect=AssertionError("allocation before authority")):
                        cg={"cap_refused":refusal(lambda:run(weight_budget_bytes=full-1),"full cap"),
                            "stale_checkpoint_refused":refusal(lambda:run(checkpoint_sha256=OLD_PINS[session][owner]),"stale checkpoint"),
                            "wrong_policy_pin_refused":refusal(lambda:run(policy_sha256="0"*64),"policy pin"),
                            "wrong_readback_refused":refusal(lambda:run(readback_sha256="0"*64),"pinned independent readback")}
                        low={**policy,"max_additional_owned_bytes":197919}
                        cg["cost_policy_refused"]=refusal(lambda:run(availability_policy=low,policy_sha256=_hash(low)),"explicit cost approval")
                    require(dbpin(live)==initial and arch.resources()["resident_bytes"]==retained,
                        "activation refused unchanged archive")
                    # An injected preparation failure must leave the archived handle usable.
                    from vibeweights.abi import ContractError
                    with patch.object(activation,"_construct_receiver",side_effect=ContractError("injected preparation failure")):
                        cg["precommit_failure_refused"]=refusal(run,"injected preparation failure")
                    require(dbpin(live)==initial and not arch.closed and arch.resources()["resident_bytes"]==retained,
                        "activation precommit failure rollback")
                    ws=[];bs=[];W,B=activation.LoopedParityCore,activation.Stitch
                    def receiver(path,*args,**kw):
                        x=W(path,*args,**kw);ws.append((Path(path).resolve(),x));return x
                    def bridge(path,*args,**kw):
                        x=B(path,*args,**kw);bs.append((Path(path).resolve(),x));return x
                    with patch.object(activation,"LoopedParityCore",receiver),patch.object(activation,"Stitch",bridge),patch.object(managed,"GraphNativeCore",side_effect=AssertionError("retained graph reconstruction")),patch.object(managed,"LoopedParityCore",side_effect=AssertionError("retained receiver reconstruction")):
                        app=run()
                    new=app.pop.cores[owner]
                    cg["one_new_receiver_only"]=(type(new) is ContextWspPeer and len(ws)==len(bs)==1
                        and ws[0]==((material/chosen["root"]).resolve(),new.receiver)
                        and bs[0]==((material/chosen["bridge_root"]).resolve(),new.bridge)
                        and all(app.pop.cores[k] is v for k,v in peers.items()))
                    resource=app.resources();state=residency_snapshot(live.db,session,chain)
                    cg["actual_full_residency"]=resource["resident_bytes"]==full and resource["owners"][owner]==chosen["bytes"]
                    cg["single_reverse_event"]=state==app.state and state["revision"]==2 and state["archived"]==[] and state["important"]==[]
                    cg["old_handle_closed"]=arch.closed and refusal(arch.checkpoint,"stale/closed handle")
                    cg["old_replay_exact"]=all(app.replay(ep)==value for ep,value in saved.items())
                    v,_=oracle_for(data[0]["payload"])
                    def raw(**kw):
                        return app.pop.run(session,"forbidden192",impulse(data[0]["payload"],"histogram"),data[0]["payload"],v,
                            **{**{"oracle_id":"reactivation192","learn":False,"recall":True,"serial_budget":app.budget},**kw})
                    unchanged=dbpin(live)
                    cg["learning_refused"]=refusal(lambda:raw(learn=True),"frozen natural execution only")
                    cg["forced_selection_refused"]=refusal(lambda:raw(selection_exclusions=[owner]),"frozen natural execution only")
                    cg["wrong_runtime_verifier_refused"]=refusal(lambda:raw(oracle_id="wrong"),"verifier/budget binding")
                    cg["second_activation_refused"]=refusal(run,"stale/closed handle")
                    require(dbpin(live)==unchanged,"activation invalid transitions unchanged")
                    rows=[]
                    for i,row in enumerate(data):
                        v,_=oracle_for(row["payload"]);out=app.run(f"reactivated192-{i}",row["payload"],v,seed=i);rr=out["receipt"]
                        require(rr.get("residency")==state and not rr.get("selection_exclusions") and not rr.get("shot_ids")
                            and not rr["updates"],"activation natural receipt")
                        pair=any(x["members"]==sorted([owner,graph]) and x["assessment"]["verified"] for x in rr["serial_causal"]["attempts"])
                        rows.append({**metric(rr,row),"owner_pair":pair,"receipt_sha256":out["receipt_sha256"]})
                    cg["fresh_retention"]=all(x["correct"] for x in rows)
                    cg["natural_owner_pair"]=sum(x["owner_pair"] for x in rows)==16
                    cg["normal_cost_disclosed"]=sum(x["native_forwards"] for x in rows)==224 and sum(x["owner_steps"] for x in rows)==256
                    newpin=app.checkpoint();cg["new_checkpoint"]=newpin!=pin
                    cg["new_replay_exact"]=app.replay("reactivated192-0")["receipt_sha256"]==rows[0]["receipt_sha256"]
                    cg["release"]=app.release()["resident_bytes"]==0
                    cg["source_immutable"]=srcpins==tuple(dbpin(h) for h in upstream)
                    results[key]={"checkpoint":newpin,"prior_checkpoint":pin,"state":state,"resources":resource,
                        "authorization_sha256":_hash(app.report),"host_policy":host,"policy":policy,"readback_sha256":readpin,
                        "correct":sum(x["correct"] for x in rows),"owner_pairs":sum(x["owner_pair"] for x in rows),
                        "native_forwards":sum(x["native_forwards"] for x in rows),"owner_steps":sum(x["owner_steps"] for x in rows)}
                    records[key]=rows;gates[key]=cg
                finally:
                    if app is not None and not app.closed:app.release()
                    if arch is not None and not arch.closed:arch.release()
                    live.close();fa.close();aa.close();original.close()
        finally:sa.close();source.close()
    out={"status":"COMPLETED","contract":"serial-productive-reactivation-probe-v1","prior":7338,"new_graphs":32,
        "sources":4,"cases":40,"episodes":160,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"productive_reactivation_pass":all(all(g.values()) for g in gates.values()),
        "scope":"actual explicit CPU reference reserve policy and archive-to-active transition, no physical outage or new competence weights"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
