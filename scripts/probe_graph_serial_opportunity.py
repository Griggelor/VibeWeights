"""Actual frozen natural exposure and read-only opportunity discovery."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_reactivation_restore import restore_reactivated
from vibeweights.serial_opportunity import plan_opportunities
from vibeweights.serial_selection_readback import _check_attempts
from vibeweights import managed_serial_application as managed
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.majority_curriculum import draw_rows,audit_rows,label
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,oracle_for,dbpin,refusal,require
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_archive import PRIOR,VERIFIER
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS
from probe_graph_serial_reactivation_utility import RESTORE_DATA,RESTORE_RECORDS,cases_for
from probe_graph_serial_productive_reactivation import UTILITY_DATA,UTILITY_RECORDS
from probe_graph_serial_reactivation_restore import ACTIVE_DATA,ACTIVE_RECORDS,AUTH,READBACK
from probe_graph_serial_local_variation import DATA as REACTIVATED_DATA,RECORDS as REACTIVATED_RECORDS,PINS
from probe_graph_serial_variation_acquisition import QUAL_DATA,QUAL_RECORDS,TEACHER_LAYOUT,HELD_LAYOUT

TEACHER="31abb73c5547c9c28ec421562721c549fbbb343f9eb073f9bcf4c2cce7d62ae5"
HELD="32a1cd19bb3fcb9df460f60a7286cbe132fe7918e329dc37095293e72a584152"
ACQUISITION="4b2317df9b0369afa7051ef80b7aaad36e09f2d50ab2d0b909837d99dd948d2f"
LAYOUT=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))


def load(root,name):return json.loads((root/name).read_text())


def fixture(a):
    old,prior=previous_fixtures(return_seen=True);require(_hash(old)==PRIOR and len(prior)==6954,"opportunity historical pin")
    seen=set(prior);learning=a.source/"serial-new-owner";old=load(learning,"fixtures.json")
    require(_hash(old)==SOURCE_DATA and _hash(load(learning,"records.json"))==SOURCE_RECORDS,"opportunity exact learning")
    for row in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=row["graph"]["structure"];require(sig not in seen,"opportunity historical overlap");seen.add(sig)
    for folder,dp,rp in ((a.selection,DATA,RECORDS),(a.archive,ARCHIVE_DATA,ARCHIVE_RECORDS),
        (a.restored,RESTORE_DATA,RESTORE_RECORDS),(a.reactivation,UTILITY_DATA,UTILITY_RECORDS),
        (a.activated,ACTIVE_DATA,ACTIVE_RECORDS),(a.reactivated,REACTIVATED_DATA,REACTIVATED_RECORDS),
        (a.qualification,QUAL_DATA,QUAL_RECORDS)):
        data=load(folder,"fixtures.json");require(_hash(data)==dp and _hash(load(folder,"records.json"))==rp,"opportunity prior cohort pin")
        for r in data:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"opportunity prior overlap");seen.add(sig)
    teacher=load(a.teacher,"teacher.json");held=load(a.held,"held.json")
    report=load(a.acquisition,"report.json")
    require(len(seen)==7434 and _hash(teacher)==TEACHER and _hash(held)==HELD
        and report["acquisition_pass"] and report["teacher_sha256"]==TEACHER and report["held_sha256"]==HELD
        and report["records_sha256"]==_hash(load(a.acquisition,"records.json"))==ACQUISITION,
        "opportunity exact dev196 evidence")
    for row in teacher+held:
        sig=structural_signature(*decode(row["payload"])[:2]);require(sig not in seen,"opportunity acquisition overlap");seen.add(sig)
    require(len(seen)==7514,"opportunity exact prior structures")
    rows=draw_rows(seen,LAYOUT,seed=197101,max_payload=126);audit_rows(rows,seen,LAYOUT)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for row in rows:pairs[(row["split"],row["size"],row["pair_id"])].append(row)
    for (sp,n,_),rs in pairs.items():
        tag=(21,22,23,23)[counts[sp,n]%4];counts[sp,n]+=1
        for r in rs:
            payload=[tag,*r["payload"]];expected=float(2*label(r["payload"])[0]-1) if tag==23 else oracle_for(payload)[1]
            data.append({"payload":payload,"expected":expected,"family":"numeric-new-task" if tag==23 else "known-"+str(tag)})
    data.extend({"payload":[99,197000],"expected":None,"family":"duplicate-opaque"} for _ in range(8))
    data.extend({"payload":[77,197001+i],"expected":None,"family":"rare-opaque"} for i in range(2))
    random.Random(197102).shuffle(data);require(len(data)==42,"opportunity fresh exposure count")
    return data


def verifier(row):
    e=row["expected"]
    def score(values):
        if e is None:return False,0. if values==(0.,) else -1.
        ok=values==(e,);return ok,1. if ok else 0. if values==(0.,) else -1.
    return score


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","selection","archive","restored","reactivation","activated","reactivated","qualification","teacher","held","acquisition","output"):
        p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    data=fixture(a);_write(root/"fixtures.json",data)
    learning=a.source/"serial-new-owner";material=(a.source/"serial-admission").resolve()
    selected=cases_for(load(a.selection,"fixtures.json"));utility=cases_for(load(a.reactivation,"fixtures.json"))
    rr=load(a.reactivated,"report.json");ar=load(a.activated,"report.json")
    require(rr["reactivated_restore_pass"] and ar["productive_reactivation_pass"],"opportunity exact lifecycle")
    results={};records={};gates={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");sa=Cooperation(a.selection/f"{session}-inactive.sqlite")
        try:
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("opportunity",key,flush=True)
                require(rr["results"][key]["checkpoint"]==pin,"opportunity exact current checkpoint")
                original=Cooperation(a.reactivated/f"{key}.sqlite");arch=Cooperation(a.restored/f"{key}.sqlite")
                aa=Cooperation(a.reactivation/f"{key}-retained.sqlite");fa=Cooperation(a.reactivation/f"{key}-full.sqlite")
                live=Cooperation(root/f"{key}.sqlite");original.db.backup(live.db);app=None
                try:
                    upstream=(original,arch,source,sa,aa,fa);srcpins=tuple(dbpin(h) for h in upstream)
                    app=restore_reactivated(live,session,pin,archived_source=arch,source=source,selection_audit=sa,
                        archive_audit=aa,full_audit=fa,utility_cases=utility,selection_cases=selected,
                        evidence_oracle_id="selection187",utility_oracle_id="reactivation191",material_root=material,
                        weight_budget_bytes=692980,oracle_id="reactivation192",verifier_sha256=VERIFIER,
                        policy_sha256=_hash(ar["results"][key]["policy"]),readback_sha256=READBACK[key])
                    def plan(p=pin,**kw):
                        return plan_opportunities(live,session,p,authorization_sha256=AUTH[key],seed=197103,**kw)
                    initial=plan(max_requests=2)
                    require({q["context"] for q in initial["requests"]}=={98},"opportunity original opaque history")
                    rows=[]
                    for i,row in enumerate(data):
                        v=verifier(row);out=app.run(f"opportunity197-{i}",row["payload"],v,seed=i);receipt=out["receipt"]
                        actual=_check_attempts(receipt,v,app.budget);tag=row["payload"][0]
                        rows.append({"episode":receipt["episode"],"receipt_sha256":out["receipt_sha256"],"context":tag,
                            "verified":receipt["verified"],"released":receipt["released"],"native_forwards":actual["native_forwards"]})
                    newpin=app.checkpoint();require(newpin!=pin,"opportunity advanced source")
                    resource=app.release();before=dbpin(live)
                    with patch.object(managed,"GraphNativeCore",side_effect=AssertionError("unexpected graph construction")),patch.object(managed,"LoopedParityCore",side_effect=AssertionError("unexpected receiver construction")),patch.object(managed,"Stitch",side_effect=AssertionError("unexpected bridge construction")):
                        q=plan(newpin,max_requests=2);zero=plan(newpin,max_requests=0);one=plan(newpin,max_requests=1)
                        ctx={x["context"]:x for x in q["contexts"]};requests={x["context"]:x for x in q["requests"]}
                        cg={"exact_current_readback":q==plan(newpin,max_requests=2),
                            "stale_refused":refusal(lambda:plan(max_requests=2),"stale checkpoint"),
                            "known_solved":all(x["verified"] and x["native_forwards"]>0 for x in rows if x["context"] in (21,22)),
                            "new_task_unresolved":all(not x["verified"] and x["released"] is None and x["native_forwards"]==0 for x in rows if x["context"]==23),
                            "distinct_new_context":ctx[23]["distinct_payloads"]==ctx[23]["unresolved"]==ctx[23]["no_native_work_unresolved"]==16,
                            "duplicate_not_inflated":ctx[99]["distinct_payloads"]==ctx[99]["unresolved"]==1 and 99 not in requests,
                            "rare_not_requested":ctx[77]["distinct_payloads"]==2 and 77 not in requests,
                            "only_repeated_unresolved":set(requests)=={23,98},
                            "bounded_capacity":zero["requests"]==q["requests"]==one["requests"] and zero["chosen"]==[]
                                and len(one["chosen"])==1 and len(q["chosen"])==2 and one["chosen"]==q["chosen"][:1],
                            "no_attribution_or_learning":not q["learning_authorized"] and not q["admission_authorized"]
                                and all(x["owner"] is None and x["kind"]=="exploration-only" and not x["learning_authorized"] and not x["admission_authorized"]
                                    for x in requests.values()),
                            "read_only":before==dbpin(live),"release":resource["resident_bytes"]==0,
                            "upstream_immutable":srcpins==tuple(dbpin(h) for h in upstream)}
                    _write(root/f"{key}-plan.json",q)
                    results[key]={"checkpoint":newpin,"prior_checkpoint":pin,"plan_sha256":_hash(q),
                        "observations":q["observations"],"contexts":[{k:v for k,v in c.items() if k!="evidence"} for c in q["contexts"]],
                        "requests":q["requests"],"chosen":q["chosen"]}
                    records[key]=rows;gates[key]=cg
                finally:
                    if app is not None and not app.closed:app.release()
                    live.close();fa.close();aa.close();arch.close();original.close()
        finally:sa.close();source.close()
    out={"status":"COMPLETED","contract":"serial-experience-opportunity-probe-v1","prior":7514,
        "new_graphs":32,"sources":4,"episodes":168,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"opportunity_pass":all(all(g.values()) for g in gates.values()),
        "scope":"host supplied exposure stream, autonomous receipt-based exploration requests, no semantic gap/learning authority or admission"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
