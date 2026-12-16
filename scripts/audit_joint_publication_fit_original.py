"""Read-only strict independent original audit of the completed dev660 study."""
import argparse,json,tempfile,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from probe_native_joint_publication_fit_control import CONTRACT as ORIGINAL,session
from probe_native_private_observation_reception import PARENT,WIDTH
from cohort_joint_publication_fit_control import ARMS,WORLDS,OWNERS,ORACLE_ID,BUDGETS,cohort,readout,summarize
from audit_native_joint_conflict_control import sha,verify_annotations,neutral
from audit_matched_publication_intervention import inspect_journal

CONTRACT="dev661-original-joint-publication-fit-audit-v1"
LIMIT=128*1024**2

def review_world(path,digest,pattern,*,portable=False):
    require(pattern in WORLDS and path.stat().st_size<=LIMIT and sha(path.read_bytes())==digest,"exact original ZIP")
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        expected={"report.json","cold.json",*(a+".sqlite" for a in ARMS)}
        require(len(z.namelist())==len(expected) and set(z.namelist())==expected
            and sum(v.file_size for v in z.infolist())<=LIMIT and z.testzip() is None,"exact original intact members")
        rb=z.read("report.json");cb=z.read("cold.json");r=json.loads(rb);cold=json.loads(cb);tasks=cohort(pattern)
        require(r["contract"]==cold["contract"]==ORIGINAL and r["status"]=="COMPLETED" and r["pattern"]==pattern
            and r["source"]["state_sha256"]==PARENT and r["cohort"]==tasks and r["cohort_sha256"]==pin(tasks)
            and r["budgets"]==BUDGETS and set(r["arms"])==set(ARMS)
            and r["native_core_training_steps"]==0 and r["held_heads_frozen"]
            and r["independent_actual_arm_histories"] and not r["matched_actual_compute"]
            and not r["withheld_private_text_assessed"] and not r["automatic_selection"]
            and not r["semantic_generalization_proven"] and not r["admission"]
            and cold["cold_exact"] and cold["report_sha256"]==sha(rb)
            and not cold["native_outputs_regenerated"] and not cold["admission"],"exact original completed and cold contract")
        pins={o:pin({q["question"]:q["private_observations"][o] for rows in tasks.values() for q in rows}) for o in OWNERS}
        widths=dict(activation=WIDTH,invitation=WIDTH,publication=WIDTH+66,reception=2*(WIDTH+66))
        result={}
        for arm in ARMS:
            v=r["arms"][arm];s=session(pattern,arm)
            require(v["private_input_pins"]==pins and set(v["initial_heads"])==set(widths)
                and all(set(v["initial_heads"][k])==set(OWNERS)
                    and all(neutral(h,widths[k]) for h in v["initial_heads"][k].values()) for k in widths),
                "exact matched inputs and neutral heads")
            detail=[]
            for split in ("practice","held"):
                for q,x in zip(tasks[split],v[split],strict=True):
                    y=x["receipt"];nt=y["native_text"]
                    require(y["session"]==s and y["episode"]==q["id"] and y["payload"]==q["question"]
                        and y["oracle_id"]==ORACLE_ID and nt["budget"]==BUDGETS[arm]
                        and y["members"]==y["self_activated"]==sorted(OWNERS) and not y["shot_ids"]
                        and y["released"] is None and readout(q,y,arm)==x["readout"]
                        and nt["public_learning_resolution"]["requested_learning"]==(split=="practice"),
                        "exact original native scope and readout")
                    if split=="held":
                        require(not y["updates"] and not nt["reception"]["updates"] and not nt["communication"]["updates"],
                            "exact frozen held")
                    else:
                        require(all(("fit" in u)==(arm=="stratified") for u in nt["communication"]["updates"]),
                            "exact arm-specific publication update policy")
                    detail.append(dict(split=split,episode=q["id"],kind=q["kind"],readout=x["readout"],**verify_annotations(q,y,"joint")))
            journal=z.read(arm+".sqlite")
            # Strict default unchanged. Explicit separate scalar-only exact-material diagnostic.
            records,full=inspect_journal(journal,Path(td)/(arm+".sqlite"),v["practice"]+v["held"],s,v["replay"],v["heads_before_held"],portable=portable)
            require(len(records)==8 and full["episodes"]==8,"complete original chronological history")
            totals={split:summarize(v[split]) for split in ("practice","held")}
            calls=sum(x["readout"]["native_calls"] for x in detail)
            require(totals==v["totals"] and calls==full["native_calls"] and 16<=calls<=48,
                "exact original aggregates and native work")
            result[arm]=dict(journal_sha256=sha(journal),totals=totals,full_replay=full,episodes=detail,native_calls=calls)
        require(r["arms"]["sgd"]["initial_heads"]==r["arms"]["stratified"]["initial_heads"]
            and r["arms"]["sgd"]["private_input_pins"]==r["arms"]["stratified"]["private_input_pins"]
            and session(pattern,"sgd")==session(pattern,"stratified")
            and sum(x["native_calls"] for x in result.values())==r["native_calls"],"matched neutral histories and total work")
    return dict(pattern=pattern,archive_sha256=digest,report_sha256=sha(rb),cold_sha256=sha(cb),source=r["source"],arms=result)

def pair_summary(worlds):
    require(set(worlds)==set(WORLDS),"both exact completed worlds")
    a,b=WORLDS
    require(worlds[a]["source"]==worlds[b]["source"] and
        all(x["question"]==y["question"] and x["expected"]!=y["expected"] for x,y in zip(cohort(a)["held"],cohort(b)["held"],strict=True)),
        "matched opposed held worlds")
    rows=[]
    for w in WORLDS:
        s,t=([x for x in worlds[w]["arms"][arm]["episodes"] if x["split"]=="held"] for arm in ARMS)
        for x,y in zip(s,t,strict=True):
            require(x["episode"]==y["episode"] and x["kind"]==y["kind"],"exact matched held episodes")
            rows.append(dict(world=w,episode=x["episode"],kind=x["kind"],sgd=x["readout"],stratified=y["readout"]))
    require(len(rows)==8,"complete matched held cohort")
    def agg(rs):
        out={}
        for arm in ARMS:
            v=[x[arm] for x in rs]
            out[arm]=dict(group_correct=sum(x["group_verified"] for x in v),receiver_correct=sum(x["receiver_verified"] is True for x in v),
                receiver_unexposed=sum(x["receiver_verified"] is None for x in v),source_public=sum(x["source_public"] for x in v),
                native_calls=sum(x["native_calls"] for x in v))
        out["paired"]=dict(group_wins=sum(not x["sgd"]["group_verified"] and x["stratified"]["group_verified"] for x in rs),
            group_losses=sum(x["sgd"]["group_verified"] and not x["stratified"]["group_verified"] for x in rs),
            receiver_wins=sum(x["sgd"]["receiver_verified"] is not True and x["stratified"]["receiver_verified"] is True for x in rs),
            receiver_losses=sum(x["sgd"]["receiver_verified"] is True and x["stratified"]["receiver_verified"] is not True for x in rs),
            exposure_changes=sum(x["sgd"]["public"]!=x["stratified"]["public"] for x in rs))
        return out
    return dict(all=agg(rows),by_kind={k:agg([x for x in rows if x["kind"]==k]) for k in ("helpful","conflict")},
        native_calls=sum(v["native_calls"] for w in worlds.values() for v in w["arms"].values()))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in WORLDS:
        p.add_argument("--"+k,type=Path,required=True);p.add_argument("--"+k+"-sha",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    worlds={k:review_world(getattr(a,k),getattr(a,k+"_sha"),k) for k in WORLDS}
    result=dict(contract=CONTRACT,worlds=worlds,paired=pair_summary(worlds),complete=True,
        historical_cold_not_regeneration=True,strict_exact_material=True,private_withheld_text_assessed=False,
        semantic_generalization_proven=False,admission=False)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")
