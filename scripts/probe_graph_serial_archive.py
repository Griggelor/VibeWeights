"""Actual frozen archive from dev186/187/188 evidence, separate native clones."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _construct,_release,_get,_episode,IMPULSE
from vibeweights.managed_expanded_serial import _boundary,_event
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_revisions import history
from vibeweights.social_selection import residency_snapshot
from vibeweights.social_serial import FOUR_POLICY
from vibeweights.social_serial_context import impulse
from vibeweights.serial_archive import authorize_archive,CHECKPOINT
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import (SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,COHORT,PINS,
    oracle_for,refusal,dbpin,require)

PRIOR="974be7f8b1c451cf2a9fc6ed265d107a98c2a207a64015c3041364930c854cb8"
VERIFIER="9"*64


def fixture(old,selection):
    p,prior=previous_fixtures(return_seen=True);require(_hash(p)==PRIOR and len(prior)==6954,"archive historical exclusion")
    seen=set(prior)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"archive dev186 overlap");seen.add(sig)
    for r in selection:
        if r["payload"][0]!=98:
            sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"archive dev187 overlap");seen.add(sig)
    require(len(seen)==7242,"archive exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=189101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,189000+i],"expected":None} for i in range(8))
    random.Random(189102).shuffle(data);require(len(data)==40,"archive cohort")
    return data


def metric(rr,r):
    a=rr["serial_causal"]["actual"]
    correct=rr["verified"]==(r["expected"] is not None) and rr["released"]==(None if r["expected"] is None else [r["expected"]])
    require(r["expected"] is not None or a["native_forwards"]==0,"archive unsupported work")
    return {"correct":correct,"native_forwards":a["native_forwards"],"owner_steps":a["owner_steps"],
        "members":rr["members"],"released":rr["released"]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--selection",type=Path,required=True);p.add_argument("--readback",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";admission=a.source/"serial-admission";selection=a.selection
    old=json.loads((learning/"fixtures.json").read_text());oldpins=json.loads((learning/"records.json").read_text())
    sel=json.loads((selection/"fixtures.json").read_text());selpins=json.loads((selection/"records.json").read_text())
    prior=json.loads((selection/"report.json").read_text());rb=json.loads((a.readback/"report.json").read_text())
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(sel)==DATA and _hash(selpins)==RECORDS
        and prior["selection_evidence_pass"] and rb["readback_pass"] and rb["source_records_sha256"]==RECORDS and rb["dataset_sha256"]==COHORT,
        "archive exact positive upstream evidence")
    cases=[]
    for r in sel:
        v,x=oracle_for(r["payload"]);require(x==r["expected"],"archive independent selection oracle")
        cases.append({"family":r["family"],"payload":r["payload"],"oracle":v})
    data=fixture(old,sel);_write(root/"fixtures.json",data);print("archive fresh cohort",_hash(data),flush=True)
    results={};records={};gates={}
    for session in ("paired-redundant","swapped-redundant"):
        key=f"{session}-inactive";control=f"{session}-empty";pin=PINS[key]
        live=Cooperation(learning/f"{key}.sqlite");audit=Cooperation(selection/f"{key}.sqlite")
        ctl=Cooperation(learning/f"{control}.sqlite");ca=Cooperation(selection/f"{control}.sqlite")
        sources=(dbpin(live),dbpin(audit),dbpin(ctl),dbpin(ca))
        try:
            chain=history(live.db,session);expansion,_=_event(live.db,session,chain)
            proof=_get(live,session,expansion["proof"]);materials=proof["materials"];sizes={r["id"]:r["bytes"] for r in materials}
            full=sum(sizes.values());source=_boundary(live.db,session,chain,expansion)
            require(prior["results"][key]["sha256"]==pin and source==prior["results"][key]["report"]["source"]
                and rb["results"][key]["report_sha256"]==pin,"archive exact source boundary")
            budget=prior["results"][key]["report"]["episode_budget"]
            def prepared(db):
                peers=_construct(admission,materials,expansion["weight_budget_bytes"],receiver_count=3)
                return peers,SocialPopulation(db,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
            def opts(owner,cap):return {"dataset_sha256":COHORT,"evidence_oracle_id":"selection187","owner":owner,
                "material_root":admission,"weight_budget_bytes":cap,"oracle_id":"archive189","verifier_sha256":VERIFIER}
            controls=Cooperation(root/f"{session}-controls.sqlite");peers=[]
            try:
                ctl.db.backup(controls.db);peers,pop=prepared(controls);before=dbpin(controls)
                cg={}
                for owner in ("a","b"):
                    cg[owner]=refusal(lambda o=owner:authorize_archive(pop,session,ca,PINS[control],cases,**opts(o,full-sizes[o])),
                        "owner not eligible")
                require(dbpin(controls)==before and residency_snapshot(controls.db,session,history(controls.db,session)) is None,
                    "archive control no mutation")
            finally:_release(peers);controls.close()
            baseline=Cooperation(root/f"{session}-baseline.sqlite");peers=[]
            try:
                live.db.backup(baseline.db);peers,pop=prepared(baseline);baseline_records=[]
                for i,r in enumerate(data):
                    v,_=oracle_for(r["payload"]);ep=f"archive189-{i}"
                    rr=pop.run(session,ep,impulse(r["payload"],"histogram"),r["payload"],v,oracle_id="archive189",
                        learn=False,recall=True,all_active=False,seed=i,serial_budget=budget)
                    rec,sha=_episode(baseline.db,session,ep,pop.spec)
                    require(not rr["historical"] and not rec.get("residency") and not rec["updates"],"archive natural baseline")
                    baseline_records.append({**metric(rec,r),"receipt_sha256":sha})
                b=_boundary(baseline.db,session,chain,expansion)
                require(b["head_chain_sha256"]==source["head_chain_sha256"],"archive baseline frozen")
            finally:_release(peers);baseline.close()
            results[session]={"baseline":{"correct":sum(x["correct"] for x in baseline_records),
                "native_forwards":sum(x["native_forwards"] for x in baseline_records),
                "owner_steps":sum(x["owner_steps"] for x in baseline_records)},"owners":{}}
            records[session]={"baseline":baseline_records};gates[session]={"empty_control_protects_or_retains":all(cg.values()),
                "baseline_exact":all(x["correct"] for x in baseline_records)}
            for owner in ("a","b"):
                print("archive",session,owner,flush=True)
                db=Cooperation(root/f"{session}-archive-{owner}.sqlite");peers=[];app=None
                try:
                    live.db.backup(db.db);peers,pop=prepared(db);cap=full-sizes[owner];before=dbpin(db)
                    refuse_cap=refusal(lambda:authorize_archive(pop,session,audit,pin,cases,**opts(owner,cap-1)),"projected cap")
                    refuse_protected=refusal(lambda:authorize_archive(pop,session,audit,pin,cases,**opts("z",full-sizes["z"])),"owner not eligible")
                    require(dbpin(db)==before,"archive preflight no mutation")
                    app=authorize_archive(pop,session,audit,pin,cases,**opts(owner,cap));resources=app.resources()
                    require(resources["resident_bytes"]==cap and resources["owners"][owner]==0,"archive actual owned release")
                    state=app.state;require(state["archived"]==[owner],"archive exact residency")
                    refuse_second=refusal(lambda:authorize_archive(pop,session,audit,pin,cases,**opts("b" if owner=="a" else "a",cap)),
                        "no prior transition")
                    v,_=oracle_for(data[0]["payload"]);pl=data[0]["payload"]
                    def blocked(**kw):
                        return pop.run(session,"archive-forbidden",impulse(pl,"histogram"),pl,v,oracle_id="archive189",
                            serial_budget=budget,**kw)
                    refuse_learn=refusal(lambda:blocked(learn=True),"frozen natural execution")
                    refuse_include=refusal(lambda:blocked(learn=False,selection_intervention=(owner,"include")),"frozen natural execution")
                    require(db.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(session,)).fetchone()==(source["episodes"],),
                        "archive refused operations no episode")
                    old_replay=app.replay("practice-0");require(old_replay["receipt_sha256"]==
                        live.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode='practice-0'",(session,)).fetchone()[0],
                        "archive old replay exact")
                    rows=[]
                    for i,r in enumerate(data):
                        v,_=oracle_for(r["payload"]);out=app.run(f"archive189-{i}",r["payload"],v,seed=i)
                        rr=out["receipt"];require(owner not in rr["members"] and not rr.get("selection_exclusions") and
                            rr.get("residency")==state and app.resources()["owners"][owner]==0,"archive natural runtime residency")
                        rows.append({**metric(rr,r),"receipt_sha256":out["receipt_sha256"]})
                    new_replay=app.replay("archive189-0");require(new_replay["receipt_sha256"]==rows[0]["receipt_sha256"],"archive new replay exact")
                    checkpoint=app.checkpoint();rec=_get(db,session,checkpoint)
                    require(rec["contract"]==CHECKPOINT and rec["state"]==state and rec["boundary"]["episodes"]==source["episodes"]+len(data),
                        "archive checkpoint boundary")
                    totals={k:sum(x[k] for x in rows) for k in ("native_forwards","owner_steps")}
                    b0=results[session]["baseline"];saved={k:b0[k]-totals[k] for k in totals}
                    results[session]["owners"][owner]={"state":state,"resources":resources,"checkpoint":checkpoint,
                        "correct":sum(x["correct"] for x in rows),**totals,"saved":saved}
                    records[session][owner]=rows
                    gates[session].update({f"{owner}_cap_refused":refuse_cap,f"{owner}_protected_refused":refuse_protected,
                        f"{owner}_second_refused":refuse_second,f"{owner}_learning_refused":refuse_learn,f"{owner}_forced_include_refused":refuse_include,
                        f"{owner}_retention":all(x["correct"] and x["released"]==b["released"] for x,b in zip(rows,baseline_records)),
                        f"{owner}_actual_savings":all(v>0 for v in saved.values()) and resources["before_bytes"]-resources["resident_bytes"]==sizes[owner],
                        f"{owner}_checkpoint_replay":True,f"{owner}_release":app.release()["resident_bytes"]==0})
                finally:
                    if app is None:_release(peers)
                    elif not app.closed:app.release()
                    db.close()
            gates[session]["source_immutable"]=sources==(dbpin(live),dbpin(audit),dbpin(ctl),dbpin(ca))
        finally:live.close();audit.close();ctl.close();ca.close()
    out={"status":"COMPLETED","contract":"serial-archive-probe-v1","prior":7242,"new_graphs":32,"cases":40,
        "assignments":2,"arms":3,"episodes":240,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"archive_pass":all(all(g.values()) for g in gates.values()),
        "scope":"proof-bound actual single archive and retained native frozen execution, no cold restore, reactivation or physical GPU/UMA claim"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
