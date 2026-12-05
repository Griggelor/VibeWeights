"""Actual frozen qualification of the four source-bound dev194 variations."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_variation_qualification import qualify_variation
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,DATA,RECORDS,oracle_for,dbpin,require
from probe_graph_serial_archive import PRIOR
from probe_graph_serial_archive_restore import ARCHIVE_DATA,ARCHIVE_RECORDS
from probe_graph_serial_reactivation_utility import RESTORE_DATA,RESTORE_RECORDS
from probe_graph_serial_productive_reactivation import UTILITY_DATA,UTILITY_RECORDS
from probe_graph_serial_reactivation_restore import ACTIVE_DATA,ACTIVE_RECORDS,AUTH
from probe_graph_serial_local_variation import DATA as REACTIVATED_DATA,RECORDS as REACTIVATED_RECORDS,PINS

def fixture(old,sel,arc,restored,utility,activated,reactivated):
    p,prior=previous_fixtures(return_seen=True);require(_hash(p)==PRIOR and len(prior)==6954,"variation qualification historical exclusion")
    seen=set(prior)
    for r in [x for rows in old.values() for x in rows if x["graph"] is not None]:
        sig=r["graph"]["structure"];require(sig not in seen,"variation qualification dev186 overlap");seen.add(sig)
    for rows in (sel,arc,restored,utility,activated,reactivated):
        for r in rows:
            if r["payload"][0]!=98:
                sig=structural_signature(*decode(r["payload"][1:])[:2]);require(sig not in seen,"variation qualification prior overlap");seen.add(sig)
    require(len(seen)==7402,"variation qualification exact prior structures")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=195101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            payload=[tag,*r["payload"]];_,expected=oracle_for(payload)
            data.append({"family":f"{context}-{sp}-{n}","payload":payload,"expected":expected})
    data.extend({"family":"unsupported","payload":[98,195000+i],"expected":None} for i in range(8))
    random.Random(195102).shuffle(data);require(len(data)==40,"variation qualification fresh cohort")
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","selection","archive","restored","reactivation","activated","reactivated","variation","output"):
        p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    learning=a.source/"serial-new-owner";material=(a.source/"serial-admission").resolve()
    def load(directory,name):return json.loads((directory/name).read_text())
    old=load(learning,"fixtures.json");require(_hash(old)==SOURCE_DATA and _hash(load(learning,"records.json"))==SOURCE_RECORDS,"qualification exact learning")
    cohorts=[]
    for directory,dataset,records in ((a.selection,DATA,RECORDS),(a.archive,ARCHIVE_DATA,ARCHIVE_RECORDS),
        (a.restored,RESTORE_DATA,RESTORE_RECORDS),(a.reactivation,UTILITY_DATA,UTILITY_RECORDS),
        (a.activated,ACTIVE_DATA,ACTIVE_RECORDS),(a.reactivated,REACTIVATED_DATA,REACTIVATED_RECORDS)):
        data=load(directory,"fixtures.json");require(_hash(data)==dataset and _hash(load(directory,"records.json"))==records,"qualification exact prior cohort")
        cohorts.append(data)
    data=fixture(old,*cohorts);cases=[{"family":r["family"],"payload":r["payload"]} for r in data]
    require(_hash(data)=="ca76279ae688df4ec6dc75b756bcb7dfc32e810a1681fc089275ee04044edcd8","qualification unchanged preregistered cohort")
    _write(root/"fixtures.json",data);print("variation qualification fresh cohort",_hash(data),flush=True)
    vr=load(a.variation,"report.json");require(vr["variation_pass"] and vr["sources"]==4,"qualification actual staging")
    rr=load(a.reactivated,"report.json");require(rr["reactivated_restore_pass"],"qualification actual source")
    results={};records={};gates={}
    for session,owners in PINS.items():
        for owner,pin in owners.items():
            key=f"{session}-archive-{owner}";print("qualify",key,flush=True)
            require(rr["results"][key]["checkpoint"]==pin,"qualification exact checkpoint")
            host=Cooperation(a.reactivated/f"{key}.sqlite")
            try:
                before=dbpin(host);folder=a.variation/key
                plan=load(folder,"plan.json");staged=vr["results"][key]
                require(plan["checkpoint"]==pin and plan["authorization_sha256"]==AUTH[key]
                    and _hash(plan)==staged["plan_sha256"] and load(folder,"report.json")==staged["report"],
                    "qualification exact staged plan")
                pins={k:v["manifest_sha256"] for k,v in staged["report"]["material"].items()}
                q,rows=qualify_variation(host,plan,material,folder,pins,cases,weight_budget_bytes=792200,forward_budget=384)
                results[key]=q;records[key]=rows
                gates[key]={"clone_exact":q["clone_reproduced"],"source_immutable":before==dbpin(host),
                    "no_admission":not q["admitted"] and not q["new_competence_claim"],
                    "actual_native_work":all(v["native_forwards"]==128 and v["bridge_calls"]==96
                        and v["supported"]==32 and v["unsupported"]==8 for v in q["arms"].values()),
                    "unsupported_abstention":all(all(v["state"] is None and not v["outputs"] and v["native_forwards"]==0
                        for v in r["arms"].values()) for r in rows if r["expected_state"] is None)}
            finally:host.close()
    out={"status":"COMPLETED","contract":"serial-variation-qualification-probe-v1","prior":7402,"new_graphs":32,
        "sources":4,"cases":40,"arms":3,"case_arm_evaluations":480,"native_forwards":1536,
        "dataset_sha256":_hash(data),"records_sha256":_hash(records),"results":results,"gates":gates,
        "measurement_pass":all(all(g.values()) for g in gates.values()),
        "mutation_retention_pass":all(q["mutation_retains_all_families"] for q in results.values()),
        "scope":"frozen exhaustive native diagnostic; identical mutation weights across four source-bound requests; not new competence or live admission"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
