"""Fresh comparison of local failure-request exploration against fixed controls."""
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
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_social_serial_discovery import fixtures as discovery_fixtures,prior_exclusions
from probe_graph_social_serial_context import Verifier,metrics

from probe_graph_social_serial_adaptation import fixtures as adaptation_fixtures

CONTRACT="social-local-failure-exploration-v1"
ADAPT_PIN="67018bfd43735776eb50d5364cd37b1d807ec145e8fe92640e004ba50faf92b0"
DISCOVERY_PIN="c5a4c7fd6a85b73d6c1fc1bc9eb29395dbd2580e660749eb4e510ba8560c5c98"
PLAN=(("practice",9,24),("practice",11,24),("adapt",9,24),("adapt",11,24),
      ("holdout",8,8),("holdout",9,8),("holdout",10,8),("holdout",11,8),("holdout",12,8),("structure_ood",9,8))
ARMS=("empty","inactive","adaptive")


def require(ok,why):
    if not ok:raise ContractError(why)


def reserved_managed_fixtures():
    with fixture_cache():
        seen=prior_exclusions();old,n=discovery_fixtures()
        require(n==len(seen)==5298 and _hash(old)==DISCOVERY_PIN,"managed exact dev170")
        seen.update(r["graph"]["structure"] for r in old if r["graph"] is not None)
        groups,n=adaptation_fixtures()
        require(n==len(seen)==5490 and _hash(groups)==ADAPT_PIN,"managed exact dev171")
        seen.update(r["graph"]["structure"] for rows in groups.values() for r in rows if r["graph"] is not None)
    require(len(seen)==5778,"managed historical exclusion")
    out={}
    for phase,seed,plan in (
        ("qualification",172101,(("practice",9,8),("practice",11,8))),
        ("practice",172102,(("practice",9,24),("practice",11,24))),
        ("held",172103,(("holdout",8,8),("holdout",9,8),("holdout",10,8),("holdout",11,8),
                         ("holdout",12,8),("structure_ood",9,8)))):
        rows=draw_rows(seen,plan,seed=seed,max_payload=126);audit_rows(rows,seen,plan)
        seen.update(r["structure"] for r in rows);pairs=defaultdict(list)
        for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
        counts=defaultdict(int);cohort=[]
        for (sp,n,pair),rs in pairs.items():
            tag=21+counts[(sp,n)]%2;counts[(sp,n)]+=1
            require(len(rs)==2,"managed matched pair")
            for r in rs:
                k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
                cohort.append({"phase":phase,"family":"reachable" if tag==21 else "unreachable",
                    "size":n,"graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
        if phase!="qualification":
            for i in range(16):
                cohort.append({"phase":phase,"family":"unsupported","size":0,"graph":None,
                    "payload":[98,172000+i+(16 if phase=="held" else 0)],"expected":None})
        random.Random(seed+1).shuffle(cohort);out[phase]=cohort
    require(len(seen)==6002 and len(out["qualification"])==32 and len(out["practice"])==len(out["held"])==112,
        "managed fixture allocation")
    return out



def fixtures():
    with fixture_cache():
        seen=prior_exclusions();old,n=discovery_fixtures()
        require(n==len(seen)==5298 and _hash(old)==DISCOVERY_PIN,"adaptation exact dev170 corpus")
        seen.update(r["graph"]["structure"] for r in old if r["graph"] is not None)
    require(len(seen)==5490,"adaptation history boundary")
    groups,n=adaptation_fixtures()
    require(n==len(seen)==5490 and _hash(groups)==ADAPT_PIN,"failure exploration exact dev171")
    seen.update(r["graph"]["structure"] for rows in groups.values() for r in rows if r["graph"] is not None)
    require(len(seen)==5778,"failure exploration dev171 boundary")
    managed=reserved_managed_fixtures()
    seen.update(r["graph"]["structure"] for rows in managed.values() for r in rows if r["graph"] is not None)
    require(len(seen)==6002,"failure exploration reserved dev172 boundary")
    # draw_rows only knows established split names. Generate each phase
    # separately with separate fixed seeds and exclude all previous phases.
    groups={}
    for phase,seed,plan in (
        ("practice",173101,(("practice",9,24),("practice",11,24))),
        ("adapt",173102,(("practice",9,24),("practice",11,24))),
        ("held",173103,PLAN[4:])):
        rows=draw_rows(seen,plan,seed=seed,max_payload=126)
        audit_rows(rows,seen,plan);seen.update(r["structure"] for r in rows)
        pairs=defaultdict(list)
        for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
        counts=defaultdict(int);out=[]
        for (sp,n,pair),rs in pairs.items():
            require(len(rs)==2,"adaptation graph pair")
            tag=21+counts[(sp,n)]%2;counts[(sp,n)]+=1
            # Objective switches while the transport tag stays the same.
            reachable=(tag==21)==(phase=="practice")
            for r in rs:
                k=r["reachable_count"] if reachable else n-r["reachable_count"]
                out.append({"phase":phase,"family":"reachable" if reachable else "unreachable",
                    "size":n,"graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
        for i in range(16):
            out.append({"phase":phase,"family":"unsupported","size":0,"graph":None,
                "payload":[98,173000+16*len(groups)+i],"expected":None})
        random.Random(seed+1).shuffle(out)
        require(len(out)==112,"adaptation phase count")
        for family in ("reachable","unreachable"):
            group=[r for r in out if r["family"]==family]
            require(len(group)==48 and sum(r["size"]%2 for r in group)==(24 if phase=="held" else 48),
                "adaptation phase balance")
        groups[phase]=out
    require(len(seen)==6290,"adaptation all fresh graph count")
    return groups,6002


def seed_for(phase,index):
    return int(_hash(["local-failure-exploration-v1",phase,index])[:16],16)%2**63


def counts():
    return dict.fromkeys(("cases","correct","joint","native_forwards","owner_steps","shot_episodes",
        "active_shot_episodes","verified_active_shots","natural_joint","failure_requests","triggered_requests"),0)


def accumulate(s,r,row,p,q):
    m=metrics(r,row,p,q);joint=all(m[k] for k in ("correct","exact_membership","preferred"))
    s["cases"]+=1;s["correct"]+=m["correct"];s["joint"]+=joint
    for k in ("native_forwards","owner_steps"):s[k]+=m[k]
    s["shot_episodes"]+=bool(r["shot_ids"])
    active=bool(r["shot_ids"] and r["self_activated"])
    s["active_shot_episodes"]+=active;s["verified_active_shots"]+=active and r["verified"]
    s["natural_joint"]+=joint and not r["shot_ids"]
    f=r.get("failure_exploration",{});s["failure_requests"]+=len(f.get("requests",[]));s["triggered_requests"]+=bool(f.get("triggered"))


def heads(db,session):
    return list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    groups,prior=fixtures();_write(root/"fixtures.json",groups)
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3);g.assert_live()
    wa=LoopedParityCore(a.wsp_source,device="cpu");wb=LoopedParityCore(a.wsp_source,device="cpu")
    ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
    paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa);swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        for order,p,q in (("paired-first","a","z"),("swapped-first","z","a")):
            cores=[ContextGraphPeer("g",g),ContextWspPeer(p,wa,paired),ContextWspPeer(q,wb,swapped)]
            initial_pins=None
            for arm in ARMS:
                session=f"{order}-{arm}"
                pop=SocialPopulation(db,cores,width=32,credit_policy=CONTEXT_POLICY,
                    impulse_source_sha256=_hash(["discovery-impulse-v1","histogram"]))
                def run(row,ep,*,learn=False,shots=0,empty=0,seed=0,failure=0):
                    v.set(row);payload=row["payload"]
                    return pop.run(session,ep,impulse(payload,"histogram"),payload,v,oracle_id="reversal",
                        all_active=False,recall=True,learn=learn,shots=shots,empty_shots=empty,seed=seed,failure_shots=failure,
                        serial_budget=diagnostic_budget(pop,payload,["g","a","z"]))
                summaries={}
                for phase in ("practice","before","adapt","held"):
                    rows=groups["held"] if phase=="before" else groups[phase]
                    # Baseline on same post-reversal held set, frozen and
                    # never used for learning or choice of training schedule.
                    h0=heads(db,session)
                    summary={k:counts() for k in ("reachable","unreachable","unsupported")}
                    for i,row in enumerate(rows):
                        learning=phase in ("practice","adapt")
                        # Constant matched exposure schedule. Only the
                        # inactive arm may add one random inactive owner
                        # while a learned coalition is already active.
                        shot=1 if phase=="adapt" and arm=="inactive" else 0
                        empty=2 if phase=="practice" or (phase=="adapt" and arm in ("empty","adaptive")) else 0
                        failure=int(arm=="adaptive" and phase in ("practice","adapt"))
                        # Same automatic policy from the beginning, not an
                        # externally signaled change point. Initial practice
                        # begins empty, so local requests cannot fire.
                        r=run(row,f"{phase}-{i}",learn=learning,shots=shot,empty=empty,seed=seed_for(phase,i),failure=failure)
                        require(len(r["shot_ids"])<=max(shot,empty,failure),"adaptation shot budget")
                        if failure:
                            f=r["failure_exploration"]
                            require(not f["triggered"] or (f["requests"] and f["selected"]==r["shot_ids"] and len(f["selected"])==1),
                                "actual local requests and random grant")
                            # Initial-phase requests are measured, not suppressed.
                        else:require("failure_exploration" not in r,"legacy policy unchanged")
                        if phase in ("before","held"):
                            require(not r["shot_ids"] and not r["updates"],"adaptation frozen evaluation")
                        if phase=="adapt" and arm=="empty":
                            require(not (r["shot_ids"] and r["self_activated"]),"adaptation control active shots")
                        if row["expected"] is None:
                            require(not r["verified"] and r["released"] is None and r["serial_causal"]["actual"]["native_forwards"]==0,
                                "adaptation unsupported abstention")
                        accumulate(summary[row["family"]],r,row,p,q)
                        records.append({"session":session,"phase":phase,"index":i,"case":_hash(row),"receipt":r})
                    if not learning:require(heads(db,session)==h0,"adaptation immutable held heads")
                    summaries[phase]=summary
                    if phase=="practice":
                        # Across arms compare actual final weights, not
                        # session-specific revision hashes.
                        pin=_hash([[o,peer,rev,w] for _,o,peer,rev,ep,prev,w,sha in heads(db,session)])
                        if initial_pins is None:initial_pins=pin
                        # Any initial divergence is recorded as a scientific gate, never hidden.
                request_replay=None
                if arm=="adaptive":
                    # Replay an old actual triggered learning episode after
                    # later episodes have committed, not just frozen held.
                    candidates=[item for item in records if item["session"]==session and
                        item["receipt"].get("failure_exploration",{}).get("triggered")]
                    request_replay=False
                    if candidates:
                        item=candidates[0];phase=item["phase"];idx=item["index"];row=groups[phase][idx]
                        old_request=item["receipt"];before=v.calls;prior_heads=heads(db,session)
                        rr=run(row,f"{phase}-{idx}",learn=True,empty=2,seed=seed_for(phase,idx),failure=1)
                        require(rr["historical"] and v.calls==before and heads(db,session)==prior_heads and
                            {k:v for k,v in rr.items() if k!="historical"}=={k:v for k,v in old_request.items() if k!="historical"},
                            "actual exploration request historical replay")
                        request_replay=True
                old=records[-1]["receipt"];before=v.calls;row=groups["held"][-1]
                replay=run(row,"held-111",seed=seed_for("held",111))
                require(replay["historical"] and v.calls==before and {k:v for k,v in replay.items() if k!="historical"}==
                    {k:v for k,v in old.items() if k!="historical"},"adaptation historical replay")
                results[session]={"phases":summaries,"initial_heads":pin,"historical_replay":True,"request_replay":request_replay}
            primary=results[f"{order}-adaptive"]["phases"]
            empty=results[f"{order}-empty"]["phases"];fixed=results[f"{order}-inactive"]["phases"]
            def work(arm):return sum(v["native_forwards"] for v in arm["adapt"].values())
            def correct(arm):return sum(arm["adapt"][k]["correct"] for k in ("reachable","unreachable"))
            gates[order]={"matched_initial":len({results[f"{order}-{a}"]["initial_heads"] for a in ARMS})==1,
                "no_initial_active_requests":sum(v["triggered_requests"] for v in primary["practice"].values())==0,
                "initial_discovery":all(primary["practice"][k]["natural_joint"]>=1 for k in ("reachable","unreachable")),
                "initial_reversal_failure":all(primary["before"][k]["joint"]==0 for k in ("reachable","unreachable")),
                "actual_local_requests":all(primary["adapt"][k]["triggered_requests"]>=1 for k in ("reachable","unreachable")),
                "actual_request_replay":results[f"{order}-adaptive"]["request_replay"] is True,
                "exact_adapted_held":all(v["joint"]==v["cases"] for v in primary["held"].values()),
                "improves_adaptation_over_empty":correct(primary)>correct(empty),
                "less_work_than_fixed":work(primary)<work(fixed),
                "no_unsupported_native_work":primary["adapt"]["unsupported"]["native_forwards"]==0}
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":288,"practice":112,"adapt":112,"held":112,
        "dataset_sha256":_hash(groups),"records_sha256":_hash(records),"results":results,"gates":gates,
        "failure_exploration_pass":all(all(v.values()) for v in gates.values()),
        "scope":"local prior failed-pair request, unchanged supplied contexts, bounded uniform inactive shot and existing empty shots; no autonomous objective discovery"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
