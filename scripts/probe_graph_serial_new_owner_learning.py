"""Actual local learning and redundancy after qualified serial admission.

Two matched independent snapshots of the same proven four-owner revision:
empty-only exploration versus bounded random inactive exposure during
learning. No forced assignment, no head edits, no task-to-owner routing.
All held/diagnostic cases frozen, fresh structures disjoint from all
historical research cohorts. No production archive or selection authority.
"""
import argparse,json,random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import FOUR_POLICY,METRICS,diagnostic_budget
from vibeweights.social_serial_context import impulse
from vibeweights.social_revisions import history
from vibeweights.managed_serial_application import _construct,_release,_get,IMPULSE
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_qualified_reactivation import fixtures as previous_fixtures
from probe_graph_social_serial_context import Verifier
from probe_graph_managed_serial import require

CONTRACT="serial-new-owner-learning-evidence-v1"
ADMISSION_DATA="33a1733843178a3a4e3524953ab7a27060a5aeedbe05cc3d68d38ec2b78144ab"
ADMISSION_RECORDS="b28bf66b85d7b2a87f186e4df8f06e2b57302eee53d024b25f6b31f93b90c413"
PRIOR_DATA="974be7f8b1c451cf2a9fc6ed265d107a98c2a207a64015c3041364930c854cb8"
ARMS=("empty","inactive")


def fixtures():
    old,prior=previous_fixtures(return_seen=True)
    require(_hash(old)==PRIOR_DATA and len(prior)==6954,"new owner exact historical exclusion")
    seen=set(prior);out={}
    for phase,seed,plan,unknown in (
        ("practice",186101,(("practice",9,24),("practice",11,24)),16),
        ("held",186102,(("holdout",8,8),("holdout",9,8),("holdout",10,8),
                         ("holdout",11,8),("holdout",12,8),("structure_ood",9,8)),16),
        ("diagnostic",186103,(("holdout",9,8),("holdout",11,8),("structure_ood",9,16)),8)):
        rows=draw_rows(seen,plan,seed=seed,max_payload=126);audit_rows(rows,seen,plan)
        seen.update(r["structure"] for r in rows);pairs=defaultdict(list)
        for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
        counts=defaultdict(int);cohort=[]
        for (sp,n,pair),rs in pairs.items():
            tag=21+counts[sp,n]%2;counts[sp,n]+=1
            require(len(rs)==2,"new owner matched pair")
            for r in rs:
                k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
                cohort.append({"family":"reachable" if tag==21 else "unreachable","size":n,
                    "graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
        cohort.extend({"family":"unsupported","size":0,"graph":None,
            "payload":[98,186000+100*(seed-186101)+i],"expected":None} for i in range(unknown))
        random.Random(seed+1).shuffle(cohort);out[phase]=cohort
    require(len(seen)==7210 and [len(out[k]) for k in ("practice","held","diagnostic")]==[112,112,72],
        "new owner exact fresh allocation")
    return out


def _heads(db,session):
    return db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)).fetchall()


def _episodes(db,session):
    return db.db.execute("SELECT * FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()


def _stats():
    return {"cases":0,"correct":0,"candidate_member":0,"candidate_pair":0,"candidate_shot":0,
        "native_forwards":0,"owner_steps":0,"natural_candidate":0}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--admission",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);source=a.admission.resolve();torch.set_num_threads(2)
    prior=json.loads((source/"report.json").read_text())
    require(prior["admission_contract_pass"] and prior["dataset_sha256"]==ADMISSION_DATA and
        prior["records_sha256"]==ADMISSION_RECORDS,"new owner exact dev184 admission reproduction")
    print("new owner fresh fixtures started",flush=True);data=fixtures();_write(root/"fixtures.json",data)
    print("new owner fresh fixtures completed",_hash(data),flush=True)
    live=Cooperation(source/"social.sqlite");v=Verifier();results={};gates={};records={}
    try:
        for order,duplicate,other,context in (("paired-redundant","a","z","reachable"),
                ("swapped-redundant","a","z","unreachable")):
            # In dev184 swapped-redundant, paired=z and swapped=a.
            original=prior["results"][order];chain=history(live.db,order)
            require(len(chain)==2 and chain[-1][1]==original["population"],"new owner exact revision")
            event=json.loads(live.db.execute("SELECT event FROM social_serial_expansion_v1 WHERE session=?",(order,)).fetchone()[0])
            require(_hash(event)==original["revision"],"new owner exact admission event")
            proof=_get(live,order,event["proof"])
            peers=_construct(source,proof["materials"],event["weight_budget_bytes"],receiver_count=3)
            try:
                baseline_heads=_heads(live,order);baseline_episodes=_episodes(live,order)
                for arm in ARMS:
                    print("new owner experiment",order,arm,flush=True)
                    db=Cooperation(root/f"{order}-{arm}.sqlite")
                    try:
                        live.db.backup(db.db)
                        pop=SocialPopulation(db,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
                        require(pop.spec==chain[-1][0] and pop._head(order,"b","")[1:]==(0,"") and
                            _heads(db,order)==baseline_heads and _episodes(db,order)==baseline_episodes,"new owner matched start")
                        owners=sorted(pop.cores)
                        plans=[diagnostic_budget(pop,r["payload"],owners) for rows in data.values() for r in rows]
                        budget={"contract":plans[0]["contract"],**{k:max(b[k] for b in plans) for k in METRICS}}
                        stats={};pins=[]
                        def run(phase,i,row,*,learn=False,exclude=()):
                            v.set(row);ep=f"learn186-{phase}-{i}"
                            seed=int(_hash(["new-owner-learning-v1",phase,i])[:16],16)%2**63
                            opts={"selection_exclusions":list(sorted(exclude))} if exclude else {}
                            rr=pop.run(order,ep,impulse(row["payload"],"histogram"),row["payload"],v,
                                oracle_id="expansion",learn=learn,recall=True,all_active=False,seed=seed,
                                shots=1 if learn and arm=="inactive" else 0,
                                empty_shots=2 if learn and arm=="empty" else 0,serial_budget=budget,**opts)
                            require(not rr["historical"] and (learn or (not rr["shot_ids"] and not rr["updates"])),
                                "new owner actual frozen intervention")
                            require(not set(exclude)&set(rr["members"]),"new owner exact exclusion")
                            if row["expected"] is None:require(rr["serial_causal"]["actual"]["native_forwards"]==0,
                                "new owner unsupported native work")
                            correct=rr["released"]==(None if row["expected"] is None else [row["expected"]]) and rr["verified"]==(row["expected"] is not None)
                            pair=next((x for x in rr["serial_causal"]["attempts"] if x["members"]==["b","g"]),None)
                            m=stats.setdefault(phase,{}).setdefault(row["family"],_stats())
                            m["cases"]+=1;m["correct"]+=correct;m["candidate_member"]+="b" in rr["members"]
                            m["candidate_pair"]+=bool(pair and pair["assessment"]["verified"])
                            m["candidate_shot"]+="b" in rr["shot_ids"]
                            m["natural_candidate"]+="b" in rr["members"] and "b" not in rr["shot_ids"]
                            m["native_forwards"]+=rr["serial_causal"]["actual"]["native_forwards"]
                            m["owner_steps"]+=rr["serial_causal"]["actual"]["owner_steps"]
                            pins.append({"episode":ep,"receipt_sha256":_hash({k:v for k,v in rr.items() if k!="historical"})})
                            return rr
                        for i,row in enumerate(data["practice"]):run("practice",i,row,learn=True)
                        trained=_heads(db,order)
                        revision=pop._head(order,"b","")[1]
                        for i,row in enumerate(data["held"]):run("held",i,row)
                        for phase,exclude in (("baseline",()),("without-original",(duplicate,)),
                            ("without-new",("b",)),("without-both",(duplicate,"b"))):
                            for i,row in enumerate(data["diagnostic"]):run(phase,i,row,exclude=exclude)
                        require(_heads(db,order)==trained and _episodes(db,order)[:len(baseline_episodes)]==baseline_episodes
                            and history(db.db,order)==chain,"new owner frozen and original history intact")
                        key=f"{order}-{arm}";results[key]={"candidate_head_revision":revision,"phases":stats}
                        records[key]=pins
                    finally:db.close()
                e=results[f"{order}-empty"];n=results[f"{order}-inactive"]
                a0=e["phases"];a1=n["phases"];noncontext="unreachable" if context=="reachable" else "reachable"
                gates[order]={
                    "both_held_correct":all(s["correct"]==s["cases"] for a in (a0,a1) for s in a["held"].values()),
                    "actual_candidate_exposure":a1["practice"][context]["candidate_shot"]>0 and
                        a1["practice"][context]["candidate_pair"]>0 and n["candidate_head_revision"]>0,
                    "natural_candidate_cooperation":a1["held"][context]["natural_candidate"]==a1["held"][context]["cases"]
                        and a1["held"][context]["candidate_pair"]==a1["held"][context]["cases"],
                    # Empty-only exploration can touch the candidate on
                    # unsupported inputs and journal neutral self updates.
                    # What matters is no supported experience or positive
                    # natural participation, not global revision == 0.
                    "empty_control_no_new_owner":all(
                        a0["practice"][f]["candidate_member"]==a0["practice"][f]["candidate_pair"]==0
                        for f in ("reachable","unreachable")) and
                        all(s["candidate_member"]==0 for s in a0["held"].values()),
                    "both_single_removals_retain":all(a1[k][context]["correct"]==a1[k][context]["cases"]
                        for k in ("without-original","without-new")),
                    "joint_removal_loses_context":a1["without-both"][context]["correct"]==0 and
                        a1["without-both"][noncontext]["correct"]==a1["without-both"][noncontext]["cases"],
                    "control_original_removal_loses_context":a0["without-original"][context]["correct"]==0,
                    "all_other_contexts_retained":all(a1[k][noncontext]["correct"]==a1[k][noncontext]["cases"]
                        for k in ("baseline","without-original","without-new","without-both")),
                    "source_immutable":_heads(live,order)==baseline_heads and _episodes(live,order)==baseline_episodes}
            finally:_release(peers)
    finally:live.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":6954,"new_graphs":256,"practice":112,"held":112,
        "diagnostic":72,"assignments":2,"arms":list(ARMS),"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"learning_redundancy_pass":all(all(x.values()) for x in gates.values()),
        "scope":"fresh controlled natural learned participation and actual frozen causal redundancy, no autonomous archive or independent new weight acquisition"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
