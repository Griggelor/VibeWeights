"""Actual frozen retention diagnostics for independently owned managed serial peers."""
import argparse
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import ManagedSerialApplication,qualify,IMPULSE,_boundary
from vibeweights.managed_serial_retention import evaluate_serial_retention
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.social_serial import CONTEXT_POLICY,diagnostic_budget,METRICS
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer
from vibeweights.social_learning import SocialPopulation
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.continual_graph_experiment import draw_second
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_managed_serial import fixtures as managed_fixtures,require,refuse
from probe_graph_social_serial_context import Verifier

CONTRACT="managed-serial-retention-evidence-v1"
MANAGED_PIN="a7b01b0de34475f1bf12bb40be7b86cc58dcdabce7490377d3c71db449c5ca2e"


def reserve(seen):
    def draw(plan,seed,cap,second=False):
        rows=(draw_second if second else draw_rows)(seen,seed=seed,plan=plan,max_payload=cap)
        seen.update(r["structure"] for r in rows)
    # Exact parallel preregistered structural recipes, independent of
    # their eventual outputs. Prior actual dev172 corpus is pinned.
    practice=(("practice",9,24),("practice",11,24))
    held=(("holdout",8,8),("holdout",9,8),("holdout",10,8),("holdout",11,8),
          ("holdout",12,8),("structure_ood",9,8))
    for seed,plan in ((173101,practice),(173102,practice),(173103,held)):draw(plan,seed,126)
    require(len(seen)==6290,"retention dev173 reservation")
    qualification=(("holdout",8,4),("holdout",10,4),("structure_ood",9,4))
    draw(qualification,174101,48);draw(qualification,174101,48,True)
    for seed,num in ((174102,8),(174103,12)):
        for j in range(3):draw((("holdout",8,num//2),("structure_ood",9,num-num//2)),seed+j,48,j==2)
    require(len(seen)==6458,"retention dev174 reservation")
    draw(qualification,177101,48);draw(qualification,177101,48,True)
    for seed,num in ((177102,4),(177112,8),(177132,4),(177142,4),(177152,4),(177162,4)):
        for j in range(3):draw((("holdout",8,num//2),("structure_ood",9,num-num//2)),seed+j,48,j==2)
    require(len(seen)==6674,"retention dev177 reservation")


def fixtures():
    with fixture_cache():
        old,prior=managed_fixtures(return_seen=True)
        require(_hash(old)==MANAGED_PIN and len(prior)==6002,"retention exact dev172 corpus")
        seen=set(prior)
    reserve(seen)
    plan=(("holdout",9,12),("structure_ood",9,12),("holdout",10,8))
    rows=draw_rows(seen,plan,seed=179101,max_payload=126);audit_rows(rows,seen,plan)
    pairs=defaultdict(list)
    for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
    counts=defaultdict(int);held=[]
    for (sp,n,pair),rs in pairs.items():
        tag=21+counts[sp,n]%2;counts[sp,n]+=1
        require(len(rs)==2,"retention matched pair")
        for r in rs:
            k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
            held.append({"family":"reachable" if tag==21 else "unreachable","size":n,
                "graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
    held.extend({"family":"unsupported","size":0,"graph":None,"payload":[98,179000+i],"expected":None} for i in range(8))
    random.Random(179001).shuffle(held)
    require(len(rows)==64 and len(held)==72,"retention exact fresh cohort")
    return old,held


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    print("retention fixtures started",flush=True);old,held=fixtures();_write(root/"fixtures.json",held)
    print("retention fixtures completed",_hash(held),flush=True)
    wsp=root/"wsp"
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        dest=wsp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.wsp_source/name,dest)
    gp=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    db=Cooperation(root/"social.sqlite");v=Verifier();reports={};gates={};records={}
    try:
        for order,p,q in (("paired-first","a","z"),("swapped-first","z","a")):
            print("retention assignment",order,flush=True)
            g=GraphNativeCore(root/"graph",expected_sha256=gp,count=3);g.assert_live()
            wa=LoopedParityCore(wsp,device="cpu");wb=LoopedParityCore(wsp,device="cpu")
            if order=="paired-first":
                ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
            paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa);swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
            cores=[ContextGraphPeer("g",g),ContextWspPeer(p,wa,paired),ContextWspPeer(q,wb,swapped)]
            pop=SocialPopulation(db,cores,width=32,credit_policy=CONTEXT_POLICY,impulse_source_sha256=IMPULSE)
            budgets=[diagnostic_budget(pop,r["payload"],["g","a","z"]) for rs in [*old.values(),held] for r in rs]
            budget={"contract":budgets[0]["contract"],**{k:max(b[k] for b in budgets) for k in METRICS}}
            cap=g.required_weight_bytes+wa.required_weight_bytes+wb.required_weight_bytes+192
            proof=qualify(db,order,material_root=root,cores=cores,cases=[r["payload"] for r in old["qualification"]],
                weight_budget_bytes=cap,serial_budget=budget)
            require(proof["qualified"],"retention actual qualification")
            g.release_weights();wa.release_weights();wb.release_weights();paired.t.clear();swapped.t.clear()
            app=ManagedSerialApplication(db,order,material_root=root,materials=proof["materials"],qualification_sha256=proof["sha256"],
                oracle=v,oracle_id="retention",verifier_sha256="8"*64,weight_budget_bytes=cap,serial_budget=budget,empty_shots=2)
            app.prepare()
            for i,row in enumerate(old["practice"]):
                v.set(row);seed=int(_hash(["managed-serial-practice-v1",i])[:16],16)%2**63
                app.run(f"practice-{i}",row["payload"],learn=True,seed=seed)
            source=_boundary(db.db,order,app._spec);calls=[]
            def oracle(row):
                def verify(value):
                    calls.append(value);y=row["expected"]
                    ok=y is not None and value==(y,)
                    return ok,1. if ok else 0. if value==(0.,) else -1.
                return verify
            cases=[{"family":r["family"],"payload":r["payload"],"oracle":oracle(r)} for r in held]
            suite={"contract":budget["contract"],**{k:budget[k]*len(cases)*4 for k in METRICS}}
            audit=Cooperation(root/f"audit-{order}.sqlite")
            try:
                opts={"weight_budget_bytes":cap,"suite_budget":suite}
                refuse(lambda:evaluate_serial_retention(app,audit,cases,**{**opts,"weight_budget_bytes":cap-1}),"weight budget exceeded")
                refuse(lambda:evaluate_serial_retention(app,audit,cases,**{**opts,"suite_budget":{**suite,"subsets":0}}),"suite budget exceeded")
                overlap=[{**cases[0],"payload":old["qualification"][0]["payload"]},*cases[1:]]
                refuse(lambda:evaluate_serial_retention(app,audit,overlap,**opts),"overlap")
                require(not calls and _boundary(db.db,order,app._spec)==source,"retention refusal before native work")
                result=evaluate_serial_retention(app,audit,cases,**opts)
                report=result["report"];stats=report["owners"];rec=result["records"]
                reports[order]={"sha256":result["sha256"],**report};records[order]=rec
                def exact_baseline(item,row):
                    a=item["arms"]["baseline"];wanted=[] if row["expected"] is None else sorted(["g",p if row["family"]=="reachable" else q])
                    return a["members"]==wanted and a["released"]==(None if row["expected"] is None else [row["expected"]])
                gates[order]={"exact_natural_baseline":all(exact_baseline(x,y) for x,y in zip(rec,held)),
                    "producer_protected":all(stats["g"]["families"][f]["regressions"]==32 for f in ("reachable","unreachable")),
                    "context_receiver_protected":stats[p]["families"]["reachable"]["regressions"]==32 and
                        stats[q]["families"]["unreachable"]["regressions"]==32,
                    "other_context_unaffected":stats[p]["families"]["unreachable"]["regressions"]==0 and
                        stats[q]["families"]["reachable"]["regressions"]==0,
                    "all_three_protected":all(s["recommendation"]=="PROTECT_MEASURED_CONTRIBUTION" for s in stats.values()),
                    "unsupported_no_native_work":all(a["native_forwards"]==0 and not a["verified"] for x in rec
                        if x["family"]=="unsupported" for a in x["arms"].values()),
                    "live_unchanged":_boundary(db.db,order,app._spec)==source and not report["selection_authorized"],
                    "budget_refusal":True}
            finally:audit.close()
            app.release()
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":6674,"new_graphs":64,"held":72,
        "dataset_sha256":_hash(held),"records_sha256":_hash(records),"results":reports,"gates":gates,
        "retention_pass":all(all(g.values()) for g in gates.values()),
        "scope":"frozen serial owner exclusion and protection only, no archive authorization or new topology"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
