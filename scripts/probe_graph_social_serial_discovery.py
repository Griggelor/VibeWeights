"""Bounded empty-workspace discovery of contextual serial coalitions.

No all-active practice, named peer shots or ideal membership inputs.
Existing SocialPopulation empty_shots is a host-supplied uniform random
budget. The model learns only from actual verified pair evidence.
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import CONTEXT_POLICY,diagnostic_budget
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer,impulse
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.serial_mixed_prior_fixtures import draw_second
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache,memoized_fixture
from probe_graph_social_serial_mixed import fixtures as mixed_fixtures,prior_structures
from probe_graph_social_serial_consent import fixtures as consent_fixtures
from probe_graph_social_serial_context import fixtures as context_fixtures,Verifier,metrics

CONTRACT="social-contextual-empty-workspace-discovery-v1"
PLAN=(("practice",9,24),("practice",11,24),("holdout",8,8),("holdout",9,8),
      ("holdout",10,8),("holdout",11,8),("holdout",12,8),("structure_ood",9,8))
PINS=("2519f96fceff4d80478531edb2281eaf4f0757a227f8213421c1bc42a4da0d2b",
      "4a0d64a0ec2e62e7cc44e4dc29369a75e35b8acde4d818cbcea7ff243509dc2e",
      "7bffb548b7ac5a30ab1dd0084914771bd26a593a5a3877044ac27e53cd542907")
BUDGETS=(0,1,2)


def require(ok,why):
    if not ok:raise ContractError(why)


@memoized_fixture
def prior_exclusions():
    with fixture_cache():
        seen=prior_structures()
        mixed,n=mixed_fixtures()
        require(n==len(seen)==4706 and _hash(mixed)==PINS[0],"discovery exact dev166")
        seen.update(s for r in mixed for s in r["structures"])
        consent,n=consent_fixtures()
        require(n==len(seen)==4898 and _hash(consent)==PINS[1],"discovery exact dev167")
        seen.update(r["structure"] for r in consent)
        context,n=context_fixtures()
        require(n==len(seen)==4994 and _hash(context)==PINS[2],"discovery exact dev168")
        seen.update(r["graph"]["structure"] for r in context if r["graph"] is not None)
    require(len(seen)==5154,"discovery dev168 boundary")
    # Reserve the already preregistered dev169 qualification and held
    # corpus with its exact generator, sizes, seed and transport cap.
    # This fixture-only reconstruction does not depend on dev169 results.
    for seed,n in ((169101,4),(169102,8)):
        plan=(("holdout",8,n),("holdout",10,n),("structure_ood",9,n))
        majority=draw_rows(seen,plan,seed=seed,max_payload=48)
        seen.update(r["structure"] for r in majority)
        second=draw_second(seen,seed=seed,plan=plan,max_payload=48)
        seen.update(r["structure"] for r in second)
    require(len(seen)==5298,"discovery history boundary")
    return seen


@memoized_fixture
def fixtures():
    seen=prior_exclusions()
    rows=draw_rows(seen,PLAN,seed=170101,max_payload=126);audit_rows(rows,seen,PLAN)
    groups=defaultdict(list)
    for r in rows:groups[(r["split"],r["size"],r["pair_id"])].append(r)
    counts=defaultdict(int);out=[]
    for (sp,n,pair),rs in groups.items():
        require(len(rs)==2,"discovery matched pair")
        tag=21+counts[(sp,n)]%2;counts[(sp,n)]+=1
        for r in rs:
            k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
            out.append({"phase":"practice" if sp=="practice" else "held","family":"reachable" if tag==21 else "unreachable",
                "size":n,"graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
    for phase in ("practice","held"):
        for i in range(16):
            out.append({"phase":phase,"family":"unsupported","size":0,"graph":None,
                "payload":[98,170000+i+(0 if phase=="practice" else 16)],"expected":None})
    rng=random.Random(170001);rng.shuffle(out)
    require(len(rows)==192 and len(out)==224,"discovery exact fixtures")
    for phase in ("practice","held"):
        for f in ("reachable","unreachable"):
            cohort=[r for r in out if r["phase"]==phase and r["family"]==f]
            require(len(cohort)==48 and sum(r["size"]%2 for r in cohort)==(48 if phase=="practice" else 24),
                "discovery context allocation")
    return out,len(seen)


def seed_for(index):
    require(type(index) is int and 0<=index<112,"discovery fixed episode index")
    return int(_hash(["empty-workspace-discovery-v1",170001,index])[:16],16)%2**63


def practice_summary():
    return {"cases":0,"exploratory_episodes":0,"exploratory_owners":0,"verified_exploration":0,
        "natural_joint":0,"native_forwards":0,"owner_steps":0,"first_natural_joint":None}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    train=[r for r in rows if r["phase"]=="practice"];held=[r for r in rows if r["phase"]=="held"]
    require(len(train)==len(held)==112,"discovery phase allocation")
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3);g.assert_live()
    wa=LoopedParityCore(a.wsp_source,device="cpu");wb=LoopedParityCore(a.wsp_source,device="cpu")
    ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
    paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa);swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        for order,p,q in (("paired-first","a","z"),("swapped-first","z","a")):
            cores=[ContextGraphPeer("g",g),ContextWspPeer(p,wa,paired),ContextWspPeer(q,wb,swapped)]
            for budget in BUDGETS:
                session=f"{order}-shots-{budget}"
                pop=SocialPopulation(db,cores,width=32,credit_policy=CONTEXT_POLICY,
                    impulse_source_sha256=_hash(["discovery-impulse-v1","histogram"]))
                require(not db.db.execute("SELECT 1 FROM social_heads_v1 WHERE session=?",(session,)).fetchone(),
                    "discovery zero initial heads")
                def run(row,ep,*,learn=False,seed=0):
                    v.set(row);payload=row["payload"]
                    return pop.run(session,ep,impulse(payload,"histogram"),payload,v,oracle_id="discovery",
                        all_active=False,recall=True,learn=learn,empty_shots=budget if learn else 0,seed=seed,
                        serial_budget=diagnostic_budget(pop,payload,["g","a","z"]))
                practice={f:practice_summary() for f in ("reachable","unreachable","unsupported")}
                for i,row in enumerate(train):
                    rec=run(row,f"practice-{i}",learn=True,seed=seed_for(i));m=metrics(rec,row,p,q);s=practice[row["family"]]
                    s["cases"]+=1;s["native_forwards"]+=m["native_forwards"];s["owner_steps"]+=m["owner_steps"]
                    shot=rec["shot_ids"];require(len(shot)<=budget and not (shot and rec["self_activated"]),
                        "discovery random empty-only exposure")
                    if shot:
                        require(rec["empty_shots"]["triggered"] and rec["empty_shots"]["used"]==len(shot),
                            "discovery recorded empty exploration")
                        # Uniform draw is fixed by the existing scheduler seed.
                        # No ideal owner set is supplied as a selection input.
                        require(shot==random.Random(seed_for(i)).sample(["a","g","z"],budget),
                            "discovery actual uniform shot draw")
                        s["exploratory_episodes"]+=1;s["exploratory_owners"]+=len(shot)
                        s["verified_exploration"]+=rec["verified"]
                    if not shot and m["correct"] and m["exact_membership"] and m["preferred"]:
                        s["natural_joint"]+=1
                        if s["first_natural_joint"] is None:s["first_natural_joint"]=i
                    if row["expected"] is None:
                        require(rec["released"] is None and m["native_forwards"]==0 and
                            all(x==0. for x in rec["serial_causal"]["activation_credit"].values()),
                            "discovery unsupported neutral")
                    # All practice coalitions must arise from local heads,
                    # invitations or random budget; never forced participants.
                    require(not (budget==0 and (rec["members"] or shot)),"discovery no-shot baseline")
                    records.append({"session":session,"phase":"practice","case":_hash(row),"index":i,"receipt":rec})
                heads=list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))
                summary={}
                for i,row in enumerate(held):
                    rec=run(row,f"held-{i}");m=metrics(rec,row,p,q)
                    key=row["family"]+("-odd" if row["size"]%2 else "-even") if row["expected"] is not None else "unsupported"
                    s=summary.setdefault(key,{"cases":0,"correct":0,"exact_membership":0,"preferred":0,"joint":0,
                        "native_forwards":0,"owner_steps":0})
                    require(not rec["shot_ids"] and not rec["updates"],"discovery frozen held without shots")
                    s["cases"]+=1;s["joint"]+=all(m[k] for k in ("correct","exact_membership","preferred"))
                    for k in ("correct","exact_membership","preferred","native_forwards","owner_steps"):s[k]+=m[k]
                    records.append({"session":session,"phase":"held","case":_hash(row),"index":i,"receipt":rec})
                require(heads==list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,))),
                    "discovery frozen heads")
                before=v.calls;old=records[-1]["receipt"];again=run(held[-1],f"held-{len(held)-1}")
                require(again["historical"] and v.calls==before and {k:v for k,v in again.items() if k!="historical"}==
                    {k:v for k,v in old.items() if k!="historical"},"discovery exact replay")
                results[session]={"practice":practice,"held":summary,"frozen_heads":True,"historical_replay":True}
            primary=results[f"{order}-shots-2"];none=results[f"{order}-shots-0"];single=results[f"{order}-shots-1"]
            gates[order]={"all_natural_held":all(v["joint"]==v["cases"] for v in primary["held"].values()),
                "verified_pair_discovery":all(primary["practice"][f]["verified_exploration"]>=1 for f in ("reachable","unreachable")),
                "natural_practice_after_discovery":all(primary["practice"][f]["natural_joint"]>=1 for f in ("reachable","unreachable")),
                "bounded_exploration":all(primary["practice"][f]["exploratory_episodes"]<48 for f in ("reachable","unreachable")),
                "above_zero":sum(v["joint"] for v in primary["held"].values())>sum(v["joint"] for v in none["held"].values()),
                "above_singleton":sum(v["joint"] for v in primary["held"].values())>sum(v["joint"] for v in single["held"].values()),
                "no_unsupported_native_work":primary["practice"]["unsupported"]["native_forwards"]==primary["held"]["unsupported"]["native_forwards"]==0}
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":192,"practice":112,"held":112,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"results":results,"gates":gates,
        "discovery_pass":all(all(v.values()) for v in gates.values()),
        "scope":"host-supplied task contexts and bounded random empty-workspace shots, no forced membership or teacher owner assignments, frozen natural held; not autonomous task/goal discovery"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
