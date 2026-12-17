"""Original dev674 independent read-only audit and public outcome attribution.
No private withheld text evaluated, no held selection, no new native generation.
"""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
from vibeweights.dialogue_learning import require,pin
from vibeweights.qwen3_fragments import _hash
from vibeweights.abi import ContractError
from probe_native_canonical_publication_runtime import CONTRACT as ORIGINAL,session
from probe_native_private_observation_reception import PARENT,WIDTH
from cohort_canonical_publication_runtime import ARMS,WORLDS,OWNERS,ORACLE_ID,BUDGETS,cohort,full_cohort,readout,summarize,observation_counts
from audit_native_joint_conflict_control import sha,verify_annotations,neutral
from audit_matched_publication_intervention import inspect_journal
from structured_capsule_verifier import assess,classify

PINS={
    "dotted":"3e54de4800efeb999c70e1dade773e9703ef2da91829a3ce9affcec36aec99e0",
    "ribbed":"051258684553ff03a295674aed6ca8a2d8aa5bf1fdc099f3585f88db75dbd985",
}
REPORTS={"dotted":"7e8eea7c7368eb57ac5e78a1dde62f97474667fc5ced8e1e0a31b2412225be13",
         "ribbed":"8f5b22f53e8bd0644149572ff43f3aaf9485dbf121f00983181d9394c6e46aae"}
LIMIT=128*1024**2

def outcome(q,rec):
    public=rec["native_text"]["communication"]["published"]
    require(len(set(public))==len(public) and set(public)<=set(rec["contributions"]),"complete actual public contribution coverage")
    # The archived receipt retains private initial material too. Select public
    # owner IDs before reading or classifying any response value.
    actual={o:rec["contributions"][o] for o in public}
    source=q["observer"];receiver=next(k for k in OWNERS if k!=source)
    states={o:dict(classification=classify(v["text"],q["expected"]),terminated=v["terminated"])
            for o,v in actual.items()}
    rc=receiver in public and assess(q,{receiver:actual[receiver]})["verified"]
    sc=source in public and assess(q,{source:actual[source]})["verified"]
    group=assess(q,actual)
    require(group==dict(verified=rec["verified"],utility=rec["utility"]),"exact actual group")
    blocked=bool(rc and not group["verified"])
    # Both variants are already actually generated, only for published pair.
    variants=rec["native_text"]["exchange"]["variants"];fixed={}
    if len(public)==2:
        require(set(variants)==set(public),"complete actual public pair alternatives")
        for arm in ("with","without"):
            vals={o:v[arm] for o,v in variants.items()}
            fixed[arm]=dict(group=assess(q,vals)["verified"],receiver=assess(q,{receiver:vals[receiver]})["verified"])
    return dict(source_public=source in public,receiver_public=receiver in public,source_correct=bool(sc),
        receiver_correct=bool(rc),group_correct=group["verified"],receiver_correct_group_failed=blocked,
        source_contradiction_blocks_correct_receiver=blocked and source in states and states[source]["classification"]=="contradicted",
        source_unresolved_blocks_correct_receiver=blocked and source in states and states[source]["classification"]=="unresolved",
        source_nontermination_blocks_correct_receiver=blocked and source in states and not states[source]["terminated"],
        public_final_states=states,already_generated_uniform_variant_controls=fixed)

def read_journal(raw,path,records):
    path.write_bytes(raw)
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        require(db.execute("PRAGMA quick_check").fetchall()==[("ok",)],"intact original journal")
        rows=db.execute("SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid").fetchall()
        require(len(rows)==len(records),"complete original chronology")
        for (ep,spec,rb,h),x in zip(rows,records,strict=True):
            y=json.loads(rb)
            require(_hash(y)==h and y["episode"]==ep and y["spec_sha256"]==spec and x["receipt"]=={**y,"historical":False},
                    "exact original journal receipt")
    require(path.read_bytes()==raw,"unchanged original journal")
    return len(rows)

def review(path,world):
    require(path.stat().st_size<=LIMIT and sha(path.read_bytes())==PINS[world],"exact original ZIP")
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        expected={"report.json","cold.json",*(a+".sqlite" for a in ARMS)}
        require(len(z.namelist())==len(expected) and set(z.namelist())==expected
                and sum(v.file_size for v in z.infolist())<=LIMIT and z.testzip() is None,"exact original ZIP coverage")
        rb=z.read("report.json");r=json.loads(rb);c=json.loads(z.read("cold.json"));tasks=full_cohort(world)
        require(sha(rb)==REPORTS[world] and c["report_sha256"]==REPORTS[world]
                and r["contract"]==c["contract"]==ORIGINAL and r["status"]=="COMPLETED" and r["pattern"]==world
                and r["source"]["state_sha256"]==PARENT and r["cohort"]==tasks and r["cohort_sha256"]==pin(tasks)
                and r["budgets"]==BUDGETS and set(r["arms"])==set(ARMS)
                and r["native_core_training_steps"]==0 and r["held_heads_frozen"] and r["independent_actual_arm_histories"]
                and not r["matched_actual_compute"] and not r["withheld_private_text_assessed"]
                and not r["automatic_selection"] and not r["semantic_generalization_proven"] and not r["admission"]
                and c["cold_exact"] and not c["native_outputs_regenerated"] and not c["admission"],
                "exact original completed and cold identity")
        pins={o:pin({q["question"]:q["private_observations"][o] for rows in tasks.values() for q in rows}) for o in OWNERS}
        widths=dict(activation=WIDTH,invitation=WIDTH,publication=WIDTH+66,reception=2*(WIDTH+66))
        out={}
        for arm in ARMS:
            v=r["arms"][arm];s=session(world,arm);selected=cohort(world,arm)
            require(v["private_input_pins"]==pins and set(v["initial_heads"])==set(widths)
                    and all(set(v["initial_heads"][k])==set(OWNERS)
                    and all(neutral(h,widths[k]) for h in v["initial_heads"][k].values()) for k in widths),
                    "exact neutral original history")
            require(v["practice_order"]==[q["id"] for q in selected["practice"]]
                    and v["practice_observations"]==observation_counts(selected["practice"],v["practice"]),"exact actual practice coverage")
            details=[]
            for split in ("practice","held"):
                for q,x in zip(selected[split],v[split],strict=True):
                    y=x["receipt"];nt=y["native_text"]
                    require(y["session"]==s and y["episode"]==q["id"] and y["payload"]==q["question"]
                        and y["oracle_id"]==ORACLE_ID and nt["budget"]==BUDGETS[arm]
                        and y["members"]==y["self_activated"]==sorted(OWNERS) and not y["shot_ids"]
                        and y["released"] is None and readout(q,y,arm)==x["readout"]
                        and nt["public_learning_resolution"]["requested_learning"]==(split=="practice"),
                        "exact original scope and public readout")
                    if split=="held":
                        require(not y["updates"] and not nt["reception"]["updates"] and not nt["communication"]["updates"],
                                "frozen held heads")
                    else:
                        from vibeweights.social_canonical_ridge_reference import POLICY
                        require(all("fit" in u and ((u["fit"].get("policy")==POLICY)==(arm=="canonical-ridge")) for u in nt["communication"]["updates"]),"original exact fit profile")
                    details.append(dict(split=split,episode=q["id"],kind=q["kind"],readout=x["readout"],
                                        **verify_annotations(q,y,"joint"),outcome=outcome(q,y)))
            journal=z.read(arm+".sqlite");records=v["practice"]+v["held"];p=Path(td)/(arm+".sqlite")
            count=read_journal(journal,p,records)
            from vibeweights.social_canonical_publication import profile
            with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True)) as db:
                profile(db,s,arm=="canonical-ridge")
            require(p.read_bytes()==journal,"unchanged profile readback")
            totals={k:summarize(v[k]) for k in ("practice","held")}
            calls=sum(x["readout"]["native_calls"] for x in details)
            require(totals==v["totals"] and calls==v["replay"]["native_calls"]
                    and count==sum(map(len,selected.values())) and 2*count<=calls<=6*count,"exact original counts")
            # Separate strict/portable replays, refusal does not erase the verified
            # immutable receipts, but no full material qualification on refusal.
            replay={}
            for policy in ("strict","portable"):
                try:
                    _,full=inspect_journal(journal,p,records,s,v["replay"],v["heads_before_held"],portable=policy=="portable")
                    replay[policy]=dict(passed=True,exact_original_material=True,
                        exact_score_replay=full.get("exact_score_replay",True))
                except ContractError as e:replay[policy]=dict(passed=False,error=str(e))
                require(p.read_bytes()==journal,"unchanged original archive copy")
            out[arm]=dict(episodes=details,totals=totals,practice_observations=v["practice_observations"],
                journal_sha256=sha(journal),native_calls=calls,replay=replay)
        require(sum(x["native_calls"] for x in out.values())==r["native_calls"],"exact total native work")
    return dict(world=world,source=r["source"],report_sha256=REPORTS[world],archive_sha256=PINS[world],arms=out)

def aggregate(worlds):
    require(len(worlds)==2 and worlds[WORLDS[0]]["source"]==worlds[WORLDS[1]]["source"],"paired original parent")
    result={}
    for arm in ARMS:
        rows=[x for w in WORLDS for x in worlds[w]["arms"][arm]["episodes"] if x["split"]=="held"]
        require(len(rows)==16,"complete paired held rows")
        fields=("source_public","receiver_public","source_correct","receiver_correct","group_correct",
                "receiver_correct_group_failed","source_contradiction_blocks_correct_receiver",
                "source_unresolved_blocks_correct_receiver","source_nontermination_blocks_correct_receiver")
        def agg(rs):
            o={k:sum(x["outcome"][k] for x in rs) for k in fields}
            o["episodes"]=len(rs);o["native_calls"]=sum(x["readout"]["native_calls"] for x in rs)
            pairs=[x["outcome"]["already_generated_uniform_variant_controls"] for x in rs if x["outcome"]["already_generated_uniform_variant_controls"]]
            o["actual_public_pairs"]=len(pairs)
            o["uniform_variant_controls"]={k:{m:sum(x[k][m] for x in pairs) for m in ("group","receiver")} for k in ("with","without")}
            return o
        result[arm]=dict(all=agg(rows),by_kind={k:agg([x for x in rows if x["kind"]==k]) for k in ("helpful","conflict")})
    return result

if __name__=="__main__":
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    worlds={k:review(getattr(a,k),k) for k in WORLDS}
    strict=all(v["replay"]["strict"]["passed"] for w in worlds.values() for v in w["arms"].values())
    portable=all(v["replay"]["portable"]["passed"] for w in worlds.values() for v in w["arms"].values())
    result=dict(contract="dev675-original-canonical-runtime-audit-v1",status="COMPLETED",worlds=worlds,
        aggregate=aggregate(worlds),original_native_calls=sum(v["native_calls"] for w in worlds.values() for v in w["arms"].values()),
        exact_archived_receipts=True,strict_all_material_passed=strict,portable_all_material_passed=portable,
        historical_cold_not_regeneration=True,native_generation_calls=0,training_steps=0,
        withheld_private_text_assessed=False,held_policy_selected=False,admission=False)
    a.output.write_bytes((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
