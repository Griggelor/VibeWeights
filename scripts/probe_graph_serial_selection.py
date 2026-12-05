"""Use exact dev186 actual artifacts; do not retrain or edit heads."""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import _construct,_release,_get,_episode,IMPULSE
from vibeweights.social_revisions import history
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import FOUR_POLICY,METRICS,diagnostic_budget,plan
from vibeweights.serial_selection_evidence import evaluate_serial_selection,PROTECT,RETAIN,ELIGIBLE
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_social_serial_context import Verifier
from probe_graph_managed_serial import require

DATA="db4051a4cfd093df17c3066b5df359765083e4feea2203bf30339b3bccbd0c8f"
RECORDS="d340c004bada0a8d8e84c57c8905b7c3807a373f1fefb4aaf1ce1ac12ba5da4d"
PRIOR="974be7f8b1c451cf2a9fc6ed265d107a98c2a207a64015c3041364930c854cb8"
ADMISSION="b28bf66b85d7b2a87f186e4df8f06e2b57302eee53d024b25f6b31f93b90c413"


def fixture(old):
    p,prior=previous_fixtures(return_seen=True)
    require(_hash(p)==PRIOR and len(prior)==6954,"selection exact historical exclusion")
    seen=set(prior)
    for phase in old.values():
        for r in phase:
            if r["graph"] is not None:
                sig=r["graph"]["structure"];require(sig not in seen,"selection dev186 structure overlap");seen.add(sig)
    require(len(seen)==7210,"selection exact dev186 structure coverage")
    layout=(("holdout",8,4),("holdout",9,4),("holdout",11,4),("structure_ood",9,4))
    rows=draw_rows(seen,layout,seed=187101,max_payload=126);audit_rows(rows,seen,layout)
    pairs=defaultdict(list);counts=defaultdict(int);data=[]
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        context="reachable" if tag==21 else "unreachable"
        for r in rs:
            k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
            data.append({"family":f"{context}-{sp}-{n}","payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
    data.extend({"family":"unsupported","payload":[98,187000+i],"expected":None} for i in range(8))
    random.Random(187102).shuffle(data);require(len(data)==40,"selection exact cohort")
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);source=a.source.resolve()
    learning=source/"serial-new-owner";admission=source/"serial-admission";torch.set_num_threads(2)
    old=json.loads((learning/"fixtures.json").read_text());pins=json.loads((learning/"records.json").read_text())
    report=json.loads((learning/"report.json").read_text());prior=json.loads((admission/"report.json").read_text())
    require(_hash(old)==report["dataset_sha256"]==DATA and _hash(pins)==report["records_sha256"]==RECORDS
        and report["learning_redundancy_pass"] and prior["records_sha256"]==ADMISSION and prior["admission_contract_pass"],
        "selection exact actual dev186 source")
    data=fixture(old);_write(root/"fixtures.json",data);print("selection fresh cohort",_hash(data),flush=True)
    results={};records={};gates={}
    for order in ("paired-redundant","swapped-redundant"):
        for arm in ("empty","inactive"):
            key=f"{order}-{arm}";print("selection",key,flush=True)
            db=Cooperation(learning/f"{key}.sqlite");audit=Cooperation(root/f"{key}.sqlite");peers=[]
            try:
                chain=history(db.db,order);event=json.loads(db.db.execute(
                    "SELECT event FROM social_serial_expansion_v1 WHERE session=?",(order,)).fetchone()[0])
                require(_hash(event)==prior["results"][order]["revision"] and chain[-1][1]==prior["results"][order]["population"],
                    "selection exact expansion source")
                require(len(pins[key])==512 and all(_episode(db.db,order,x["episode"],chain[-1][0])[1]==x["receipt_sha256"]
                    for x in pins[key]),"selection exact actual learned journal")
                proof=_get(db,order,event["proof"])
                peers=_construct(admission,proof["materials"],event["weight_budget_bytes"],receiver_count=3)
                pop=SocialPopulation(db,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
                owners=sorted(pop.cores)
                plans=[diagnostic_budget(pop,r["payload"],owners) for r in data]
                per={"contract":plans[0]["contract"],**{k:max(x[k] for x in plans) for k in METRICS}}
                from itertools import combinations
                receiver_ids=sorted(r["id"] for r in proof["materials"] if r["kind"]=="receiver")
                arms=[(),*((o,) for o in owners),*combinations(receiver_ids,2)]
                sums=dict.fromkeys(METRICS,0)
                for r in data:
                    for ex in arms:
                        _,cap=plan(pop,r["payload"],[o for o in owners if o not in ex])
                        for k in METRICS:sums[k]+=cap[k]
                suite={"contract":per["contract"],**sums}
                cases=[]
                for r in data:
                    v=Verifier();v.set(r);cases.append({"family":r["family"],"payload":r["payload"],"oracle":v})
                res=evaluate_serial_selection(pop,order,audit,cases,material_root=admission,
                    weight_budget_bytes=event["weight_budget_bytes"],episode_budget=per,suite_budget=suite,oracle_id="selection187")
                q=res["report"];dec={o:s["recommendation"] for o,s in q["owners"].items()}
                results[key]={"report":q,"sha256":res["sha256"]};records[key]=res["records"]
                gates[key]={"all_baseline_correct":all(x["arms"]["baseline"]["correct"] for x in res["records"]),
                    "protected_essential":dec["g"]==dec["z"]==PROTECT,"no_authority":not q["selection_authorized"],
                    "correct_recommendations":(dec["a"]==PROTECT and dec["b"]==RETAIN if arm=="empty" else
                        dec["a"]==dec["b"]==ELIGIBLE),
                    "exclusive_redundancy":(not q["exclusive_archive_sets"] if arm=="empty" else
                        [x["owners"] for x in q["exclusive_archive_sets"]]==[["a","b"]])}
            finally:
                _release(peers);audit.close();db.close()
    out={"status":"COMPLETED","contract":"serial-selection-probe-v1","prior":7210,"new_graphs":32,
        "cases":40,"arms":8,"sources":4,"episodes":1280,"dataset_sha256":_hash(data),
        "records_sha256":_hash(records),"results":results,"gates":gates,
        "selection_evidence_pass":all(all(g.values()) for g in gates.values()),
        "scope":"frozen independent single-removal and pair-removal evidence; no archive authorization"}
    _write(root/"records.json",records);_write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
