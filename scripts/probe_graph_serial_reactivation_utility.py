"""Actual conditional reactivation utility on four measured dev190 snapshots."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _get
from vibeweights.managed_expanded_serial import _event
from vibeweights.social_revisions import history
from vibeweights.social_serial import METRICS
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_reactivation_evidence import evaluate_reactivation
from vibeweights import serial_reactivation_evidence as evidence_module
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,oracle_for,refusal,dbpin,require
from probe_graph_serial_archive import PRIOR,VERIFIER
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS,PINS as OLD_PINS

RESTORE_DATA="3613bf5fe0fe2cebaa6a86c756bc902e7e1980c7c634f009d4bb708964696f1e"
RESTORE_RECORDS="67ec8405198bb67ebdf8636a40a201aa8fbf9b5ed22290cb5483f0645c841336"
PINS={"paired-redundant":{"a":"a87b0c56f5375bf301fb8974d39ce7e9422b97b0324c1839d77e309d9f41c330",
                          "b":"e6b5952daeca50a11602cd189aa56482c3bbd3e62abb72d9e13544168ab2fe40"},
      "swapped-redundant":{"a":"3272d698dbdad6817ebc73daee78119deb53df75c6ace2d0ea3fd90beb097603",
                           "b":"3035797cdd703be0fddac982cce9486851b5fece54ed6f2c1899060f76e825c7"}}


def fixture(old,sel,arc,restored):
    p,prior=previous_fixtures(return_seen=True);require(_hash(p)==PRIOR and len(prior)==6954,"reactivation historical exclusion")
    seen=set(prior)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"reactivation dev186 overlap");seen.add(sig)
    for rows in (sel,arc,restored):
        for r in rows:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"reactivation prior overlap");seen.add(sig)
    require(len(seen)==7306,"reactivation exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=191101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,191000+i],"expected":None} for i in range(8))
    random.Random(191102).shuffle(data);require(len(data)==40,"reactivation exact fresh cohort")
    return data


def cases_for(data):
    cases=[]
    for r in data:
        v,x=oracle_for(r["payload"]);require(x==r["expected"],"reactivation independent label")
        cases.append({"family":r["family"],"payload":r["payload"],"oracle":v})
    return cases


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--selection",type=Path,required=True);p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--restored",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";admission=a.source/"serial-admission";selection=a.selection
    old=json.loads((learning/"fixtures.json").read_text());oldpins=json.loads((learning/"records.json").read_text())
    sel=json.loads((selection/"fixtures.json").read_text());selpins=json.loads((selection/"records.json").read_text())
    arc=json.loads((a.archive/"fixtures.json").read_text());arcpins=json.loads((a.archive/"records.json").read_text())
    restored=json.loads((a.restored/"fixtures.json").read_text());rpins=json.loads((a.restored/"records.json").read_text())
    rr=json.loads((a.restored/"report.json").read_text())
    require(_hash(old)==SOURCE_DATA and _hash(oldpins)==SOURCE_RECORDS and _hash(sel)==DATA and _hash(selpins)==RECORDS
        and _hash(arc)==ARCHIVE_DATA and _hash(arcpins)==ARCHIVE_RECORDS and _hash(restored)==RESTORE_DATA
        and _hash(rpins)==RESTORE_RECORDS and rr["restore_pass"] and rr["records_sha256"]==RESTORE_RECORDS,
        "reactivation exact actual upstream evidence")
    data=fixture(old,sel,arc,restored);_write(root/"fixtures.json",data);print("reactivation fresh cohort",_hash(data),flush=True)
    cases=cases_for(data);selection_cases=cases_for(sel);results={};records={};gates={}
    for session,owners in PINS.items():
        source=Cooperation(learning/f"{session}-inactive.sqlite");sa=Cooperation(selection/f"{session}-inactive.sqlite")
        try:
            chain=history(source.db,session);expansion,_=_event(source.db,session,chain)
            materials=_get(source,session,expansion["proof"])["materials"];cap=sum(r["bytes"] for r in materials)
            for owner,pin in owners.items():
                key=f"{session}-archive-{owner}";print("reactivation",key,flush=True)
                require(rr["results"][key]["checkpoint"]==pin,"reactivation exact dev190 checkpoint")
                live=Cooperation(a.restored/f"{key}.sqlite")
                aa=Cooperation(root/f"{key}-retained.sqlite");fa=Cooperation(root/f"{key}-full.sqlite")
                try:
                    cp=_get(live,session,pin);auth=live.db.execute(
                        "SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",
                        (session,cp["authorization_sha256"])).fetchone()
                    per=json.loads(auth[0])["episode_budget"]
                    suite={"contract":per["contract"],**{k:per[k]*len(data)*4 for k in METRICS}}
                    partner="b" if owner=="a" else "a"
                    opts={"selection_cases":selection_cases,"evidence_oracle_id":"selection187","material_root":admission,
                        "unavailable":partner,"weight_budget_bytes":cap,"suite_budget":suite,"oracle_id":"reactivation191",
                        "verifier_sha256":VERIFIER}
                    before=tuple(dbpin(h) for h in (live,source,sa));audit_before=(dbpin(aa),dbpin(fa))
                    def run(checkpoint=pin,cohort=cases,**kw):
                        return evaluate_reactivation(live,source,sa,aa,fa,session,checkpoint,cohort,**{**opts,**kw})
                    with patch.object(evidence_module,"_construct",side_effect=AssertionError("reactivation preflight construction")):
                        cg={"cap_refused":refusal(lambda:run(weight_budget_bytes=cap-1),"full weight preflight"),
                            "stale_checkpoint_refused":refusal(lambda:run(OLD_PINS[session][owner]),"stale checkpoint"),
                            "unmeasured_partner_refused":refusal(lambda:run(unavailable="z"),"measured redundant partner"),
                            "cohort_overlap_refused":refusal(lambda:run(cohort=[selection_cases[0],*cases[1:]]),"cohort overlap")}
                    require(audit_before==(dbpin(aa),dbpin(fa)) and before==tuple(dbpin(h) for h in (live,source,sa)),
                        "reactivation refused preflight no writes")
                    result=run();q=result["report"];records[key]=result["records"];results[key]={"report":q,"sha256":result["sha256"]}
                    cg.update(q["gates"]);cg["no_authority"]=not q["reactivation_authorized"]
                    cg["sources_immutable"]=before==tuple(dbpin(h) for h in (live,source,sa))
                    cg["cost_disclosed"]=q["additional_owned_bytes"]==197920 and q["total"]["normal_extra_forwards"]>0
                    gates[key]=cg
                finally:fa.close();aa.close();live.close()
        finally:sa.close();source.close()
    out={"status":"COMPLETED","contract":"serial-reactivation-utility-probe-v1","prior":7306,"new_graphs":32,
        "cases":40,"sources":4,"arms":4,"episodes":640,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"reactivation_utility_pass":all(all(g.values()) for g in gates.values()),
        "scope":"conditional resilience under diagnostic availability loss, no actual live reactivation or universal utility claim"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
