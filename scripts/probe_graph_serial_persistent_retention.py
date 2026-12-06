"""dev207: structurally fresh frozen competence across a real close/reopen.

Pre-registered two disjoint phases, same eight measured persistent revisions.
No training, teacher, intervention, shot, membership override, or tuning.
Technical completion is separate from the strict scientific result.
"""
import argparse
import json
import math
import random
from collections import Counter
from pathlib import Path

import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash, _write
from vibeweights.majority_curriculum import draw_rows, audit_rows, label
from vibeweights.reachability_protocol import decode, structural_signature
from vibeweights.serial_persistent_runtime import PersistentSerialApplication, execution_grant
from vibeweights.serial_persistent_assimilation import TRAINED
from vibeweights.social_serial import METRICS
from probe_graph_serial_perception_runtime import historical_exclusion, transport, CURRENT_PINS, AUTH, PER, FULL_CAP
from probe_graph_serial_persistent_revision import PINS, COMPARISON, load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_selection_readback import dbpin, refusal, require, oracle_for
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_assimilation import preflight_full_group, check_actual_native

PHASES=("before","after")
LAYOUT=(("holdout",8,6),("holdout",9,6),("holdout",11,6),("structure_ood",9,6))
PREVIOUS_PRACTICE="0d05f47f17c5f322d70495db10ce824dc403b61b47e3dc377b93ea52e673d557"
PREVIOUS_HELD="bc852d58a542d564e84306f2bd4281d035d2def48b079b2190a8f2dcc3128301"
DIAGNOSTIC="3257e73879cdcfd16a7c865cf125fb3faa72b05b5cd2b0d9f9d6a94cd470370b"
KNOWN_OPAQUE=(98,98,98,98,77,77,99,99)
FAMILIES=("21","22","23","opaque")


def audit_fresh(cohorts, excluded):
    require(len(excluded)==8202 and set(cohorts)==set(PHASES),"fresh retention exact exclusion/phase count")
    seen=set(excluded);payloads=set()
    for phase in PHASES:
        rows=cohorts[phase]
        counts=Counter()
        require(len(rows)==56,"fresh retention exact phase size")
        for r in rows:
            require(set(r)=={"payload","expected","family","structure"} and 2<=len(r["payload"])<=128,
                    "fresh retention row schema")
            p=r["payload"];f=r["family"];pin=_hash(p)
            require(pin not in payloads,"fresh retention duplicate payload");payloads.add(pin)
            if f=="opaque":
                require(p[0] in KNOWN_OPAQUE and len(p)==2 and r["expected"] is None and r["structure"] is None,
                        "fresh retention opaque row")
                counts[f,p[0]]+=1
                continue
            require(f in FAMILIES[:3] and p[0]==int(f),"fresh retention family transport")
            sig=structural_signature(*decode(p[1:])[:2])
            require(sig==r["structure"] and sig not in seen,"fresh retention prior or cross-phase overlap")
            seen.add(sig)
            expected=float(2*label(p[1:])[0]-1) if f=="23" else oracle_for(p)[1]
            require(expected==r["expected"],"fresh retention independent label")
            counts[f,expected]+=1
        wanted=Counter({(f,y):8 for f in FAMILIES[:3] for y in (-1.,1.)})
        wanted.update(Counter(("opaque",x) for x in KNOWN_OPAQUE))
        require(counts==wanted,"fresh retention exact balanced families and rare opaque tags")
    require(len(seen)==8298,"fresh retention 96 novel structures")


def prepare(a):
    seen,evaluation=historical_exclusion(a)
    previous_p=load(a.cohorts,"practice.json");previous_h=load(a.cohorts,"held.json")
    require(_hash(previous_p)==PREVIOUS_PRACTICE and _hash(previous_h)==PREVIOUS_HELD,
            "fresh retention exact dev203 exclusion")
    for row in previous_p+previous_h:
        if row["structure"] is None:continue
        sig=structural_signature(*decode(row["payload"][1:])[:2])
        require(sig==row["structure"] and sig not in seen,"fresh retention prior dev203 overlap")
        seen.add(sig)
    require(len(seen)==8202,"fresh retention full historical exclusion")
    exclusion=sorted(seen)
    cohorts={};raw={}
    for i,phase in enumerate(PHASES):
        rows=draw_rows(seen,LAYOUT,seed=207101+i,max_payload=126)
        audit_rows(rows,seen,LAYOUT)
        seen.update(r["structure"] for r in rows)
        raw[phase]=rows
        data=transport(rows,207201+i)
        data.extend({"payload":[tag,207000+100*i+j],"expected":None,"family":"opaque","structure":None}
                    for j,tag in enumerate(KNOWN_OPAQUE))
        random.Random(207301+i).shuffle(data)
        cohorts[phase]=data
    audit_fresh(cohorts,exclusion)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    pins={"contract":"persistent-fresh-cohort-v1","excluded_count":8202,"excluded_sha256":_hash(exclusion),
          "raw_sha256":_hash(raw),"cohorts_sha256":_hash(cohorts),"phase_cases":56,
          "prior_practice_sha256":PREVIOUS_PRACTICE,"prior_held_sha256":PREVIOUS_HELD,
          "evaluation_sha256":_hash(evaluation)}
    for name,value in (("excluded",exclusion),("raw",raw),("cohorts",cohorts),("pins",pins)):
        _write(out/(name+".json"),value)
    print(json.dumps(pins,indent=2))


def read_cohorts(root):
    pins=load(root,"pins.json");excluded=load(root,"excluded.json")
    raw=load(root,"raw.json");cohorts=load(root,"cohorts.json")
    require(pins["contract"]=="persistent-fresh-cohort-v1" and pins["excluded_count"]==8202
            and len(excluded)==len(set(excluded))==8202 and excluded==sorted(excluded)
            and pins["excluded_sha256"]==_hash(excluded) and pins["raw_sha256"]==_hash(raw)
            and pins["cohorts_sha256"]==_hash(cohorts) and pins["phase_cases"]==56
            and pins["prior_practice_sha256"]==PREVIOUS_PRACTICE and pins["prior_held_sha256"]==PREVIOUS_HELD,
            "fresh retention immutable generated cohort")
    audit_fresh(cohorts,excluded)
    seen=set(excluded)
    for i,phase in enumerate(PHASES):
        audit_rows(raw[phase],seen,LAYOUT)
        seen.update(r["structure"] for r in raw[phase])
        data=transport(raw[phase],207201+i)
        data.extend({"payload":[tag,207000+100*i+j],"expected":None,"family":"opaque","structure":None}
                    for j,tag in enumerate(KNOWN_OPAQUE))
        random.Random(207301+i).shuffle(data)
        require(data==cohorts[phase],"fresh retention exact matched-pair transport")
    return cohorts,pins


def check_actual(rr,row):
    serial=rr["serial_causal"];score=verifier(row);total=dict.fromkeys(METRICS,0)
    require(rr["payload"]==row["payload"] and not rr["updates"] and not rr["shot_ids"]
            and not any(k in rr for k in ("selection_intervention","selection_exclusions")),
            "fresh retention teacher-off frozen natural receipt")
    for a in serial["attempts"]:
        values=a["contributions"]
        require(set(values)==set(a["members"]),"fresh retention intervention owners")
        candidate=[math.fsum(v[0] for v in values.values())]
        ok,u=score(tuple(candidate))
        require(candidate==a["candidate"] and a["assessment"]==
                {"verified":bool(ok and candidate[0] in (-1.,1.)),"utility":float(u)},
                "fresh retention independently verified actual intervention")
        for k in METRICS:total[k]+=a["usage"][k]
    require(total==serial["actual"] and all(total[k]<=serial["planned"][k]<=PER[k] for k in METRICS),
            "fresh retention actual resource accounting")
    check_actual_native(total)
    return total


def record(row,result):
    rr=result["receipt"];serial=rr["serial_causal"]
    total=check_actual(rr,row)
    require(_hash(rr)==result["receipt_sha256"],"fresh retention actual receipt pin")
    return {"episode":rr["episode"],"receipt_sha256":result["receipt_sha256"],"family":row["family"],
            "structure":row["structure"],"expected":row["expected"],"released":rr["released"],
            "verified":rr["verified"],"members":rr["members"],"self_activated":rr["self_activated"],
            "learned_independent":serial["independent_competence"].get("learned",False),
            "learned_causal":serial["participation_credit"].get("learned",0.),"actual":total}


def summarize(records):
    families={}
    for f in FAMILIES:
        rows=[r for r in records if r["family"]==f]
        families[f]={"cases":len(rows),"correct":sum(r["released"]==([r["expected"]] if r["expected"] is not None else None) for r in rows),
                     "abstentions":sum(r["released"] is None for r in rows),
                     "new_natural":sum("learned" in r["self_activated"] for r in rows),
                     "new_independent":sum(r["learned_independent"] is True for r in rows),
                     "new_causal":sum(r["learned_causal"]==1. for r in rows),
                     "new_membership":sum("learned" in r["members"] for r in rows),
                     "old_membership":sum(len(set(r["members"])-{"learned"}) for r in rows),
                     "work":{k:sum(r["actual"][k] for r in rows) for k in METRICS}}
    return families


def scientific(families):
    a,b,c,d=(families[f] for f in FAMILIES)
    return {"old21_retained":a["cases"]==a["correct"]==16,
            "old22_retained":b["cases"]==b["correct"]==16,
            "new23_retained":c["cases"]==c["correct"]==16,
            "opaque_abstention":d["cases"]==d["abstentions"]==d["correct"]==8 and d["old_membership"]==0 and d["work"]["native_forwards"]==0,
            "new_natural_independent_causal":c["new_natural"]==c["new_independent"]==c["new_causal"]==c["new_membership"]==16,
            "no_new_on_old_or_opaque":a["new_membership"]==b["new_membership"]==d["new_membership"]==0,
            "no_old_on_new":c["old_membership"]==0}


def measure(a):
    torch.set_num_threads(2)
    require(a.key in CURRENT_PINS and a.arm in TRAINED,"fresh retention exact source arm")
    key,arm=a.key,a.arm
    session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
    cohorts,pins=read_cohorts(a.fresh)
    comparison=load(a.comparison,"report.json");migrated=load(a.migrated,"report.json")
    records=load(a.migrated,"records.json");practice=load(a.cohorts,"practice.json");held=load(a.cohorts,"held.json")
    evaluation=load(a.request_evidence,"report.json");revision=load(a.revision,"report.json");diagnostic=load(a.runtime,"report.json")
    require(_hash(comparison)==COMPARISON and _hash(evaluation)==pins["evaluation_sha256"]
            and _hash(practice)==PREVIOUS_PRACTICE and _hash(held)==PREVIOUS_HELD
            and revision["revision_pass"] and diagnostic["runtime_pass"]
            and not diagnostic["fresh_scientific_holdout_pass"] and diagnostic["diagnostic_cases_sha256"]==DIAGNOSTIC
            and diagnostic["new_native_episodes"]==32
            and set(diagnostic["results"])==set(EVENTS)
            and all(len(g)==17 and all(v is True for v in g.values()) for arms in diagnostic["gates"].values() for g in arms.values()),
            "fresh retention actual prior runtime evidence")
    source=revision["results"][key][arm];diag=diagnostic["results"][key][arm]
    trans=load(a.revision,f"{key}-{arm}-event.json")
    require(source["event_sha256"]==trans["sha256"]==diag["event_sha256"]==EVENTS[key][arm]
            and source["plan_sha256"]==PINS[key][arm] and diag["boundary"]["new_episodes"]==4,
            "fresh retention exact measured revision/runtime identity")
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    measured=Cooperation(a.revision/f"{key}-{arm}.sqlite")
    livepath=out/"live.sqlite";live=Cooperation(livepath);app=None
    try:
        original_pin,audit_pin,measured_pin=map(dbpin,(original,audit,measured))
        measured.db.backup(live.db)
        verifier_pin=_hash(["dev207-independent-bfs-closure-majority-parity-verifier-v1",pins["cohorts_sha256"]])
        grant=execution_grant(trans,authority_sha256=_hash(["dev207-frozen-research-host",key,arm,pins["cohorts_sha256"]]),
                              verifier_sha256=verifier_pin,oracle_id="persistent207",max_new_episodes=112)
        opts=dict(expected_event_sha256=source["event_sha256"],expected_plan_sha256=source["plan_sha256"],
                  expected_grant_sha256=source["grant_sha256"],grant=grant,execution_grant_sha256=_hash(grant),
                  oracle_id="persistent207",verifier_sha256=verifier_pin,weight_budget_bytes=FULL_CAP,
                  authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
                  comparison=comparison,comparison_sha256=COMPARISON,migrated=migrated,records=records,
                  practice=practice,held=held,evaluation=evaluation,execution=load(a.models/key,"request-execution.json"),
                  material_root=(a.source/"serial-admission").resolve(),child_root=a.models/key/arm.split("-")[0]/"trained",
                  episode_budget=PER,verifier=lambda row,value:verifier(row)(value))
        def restore(pin):
            return PersistentSerialApplication.restore(live,original,audit,session,checkpoint,expected_checkpoint_sha256=pin,**opts)
        app=PersistentSerialApplication(live,original,audit,session,checkpoint,**opts)
        require(app.resources()["resident_bytes"]==0 and app.prepare()["resident_bytes"]==792212,
                "fresh retention initial cold material")
        bases=app._pop._bases.copy()
        head_pin=app._boundary["head_bases_sha256"]
        require(head_pin==diag["boundary"]["head_bases_sha256"],"fresh retention exact measured dev206 head bases")
        max_plan=preflight_full_group(app._pop,cohorts["before"]+cohorts["after"])
        actual={};summaries={};science={};checkpoints={}
        for i,phase in enumerate(PHASES):
            print("fresh retention",key,arm,phase,flush=True)
            actual[phase]=[]
            for j,row in enumerate(cohorts[phase]):
                result=app.run(f"dev207-{phase}-{j}",row["payload"],verifier(row),seed=207400+i*100+j)
                actual[phase].append(record(row,result))
            summaries[phase]=summarize(actual[phase]);science[phase]=scientific(summaries[phase])
            require(app._pop._bases==bases and app._boundary["head_bases_sha256"]==head_pin,
                    "fresh retention exact frozen bases")
            checkpoints[phase]=app.checkpoint()
            require(app._boundary["new_episodes"]==56*(i+1) and app.release()["resident_bytes"]==0,
                    "fresh retention phase persisted and released")
            live.close();live=Cooperation(livepath)
            app=restore(checkpoints[phase])
            require(app.resources()["resident_bytes"]==0 and app._boundary["new_episodes"]==56*(i+1),
                    "fresh retention actual cold reopen")
            for rec in actual[phase]:
                require(app.replay(rec["episode"])["receipt_sha256"]==rec["receipt_sha256"],
                        "fresh retention actual cold phase replay")
            if phase=="before":
                require(app.prepare()["resident_bytes"]==792212 and app._pop._bases==bases,
                        "fresh retention exact restart")
        require(refusal(lambda:restore(checkpoints["before"]),"stale checkpoint"),
                "fresh retention stale checkpoint refusal")
        for ep,sha in original.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT 1",(session,)):
            require(app.replay(ep)["receipt_sha256"]==sha,"fresh retention old historical replay")
        ep,sha=original.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT 1",(session,)).fetchone()
        require(app.replay(ep)["receipt_sha256"]==sha,"fresh retention last old historical replay")
        require(tuple(map(dbpin,(original,audit,measured)))==(original_pin,audit_pin,measured_pin),
                "fresh retention original/audit/transition immutable")
        technical={"actual_112":sum(map(len,actual.values()))==112,"cold_reopen":True,
                   "no_learning":True,"exact_head_bases":True,"original_prefix":True,"all_phase_receipts_replayed":True,
                   "stale_refused":True,"source_audit_transition_immutable":True,"resource_caps":True}
        report={"contract":"persistent-fresh-retention-arm-v1","status":"COMPLETED","source":key,"arm":arm,
                "cohort_sha256":pins["cohorts_sha256"],"event_sha256":source["event_sha256"],
                "execution_grant":grant,"execution_grant_sha256":_hash(grant),"checkpoints":checkpoints,
                "boundary":app._boundary,"head_bases_sha256":head_pin,"max_full_group_plan":max_plan,
                "records_sha256":_hash(actual),"families":summaries,"technical":technical,"scientific":science,
                "measurement_pass":all(technical.values()),"retention_pass":all(all(g.values()) for g in science.values()),
                "learning_authorized":False}
        _write(out/"records.json",actual);_write(out/"report.json",report)
        print(json.dumps(report,indent=2))
    finally:
        if app is not None:app._release_material()
        for h in (live,original,audit,measured):h.close()


def compare(a):
    cohorts,pins=read_cohorts(a.fresh);results={};gates={};total=0
    for key in sorted(CURRENT_PINS):
        results[key]={};gates[key]={}
        for arm in TRAINED:
            folder=a.measurements/f"retention-{key}-{arm}"
            r=load(folder,"report.json");actual=load(folder,"records.json")
            require(r["contract"]=="persistent-fresh-retention-arm-v1" and r["status"]=="COMPLETED"
                    and r["source"]==key and r["arm"]==arm and r["event_sha256"]==EVENTS[key][arm]
                    and r["cohort_sha256"]==pins["cohorts_sha256"] and r["records_sha256"]==_hash(actual)
                    and r["measurement_pass"] and all(r["technical"].values()) and not r["learning_authorized"],
                    "fresh retention exact measured arm")
            for phase in PHASES:
                rows=actual[phase]
                require(len(rows)==56 and all((v["family"],v["structure"],v["expected"])==
                            (x["family"],x["structure"],x["expected"]) for v,x in zip(rows,cohorts[phase])),
                        "fresh retention measured row alignment")
                total+=len(rows)
                require(r["families"][phase]==summarize(rows)
                        and r["scientific"][phase]==scientific(r["families"][phase]),"fresh retention independent summary")
            require(r["retention_pass"]==all(all(g.values()) for g in r["scientific"].values()),
                    "fresh retention science result integrity")
            results[key][arm]=r;gates[key][arm]=r["scientific"]
    require(total==896,"fresh retention exact episode count")
    report={"contract":"persistent-fresh-retention-probe-v1","status":"COMPLETED","sources":4,"arms":2,
            "excluded_structures":8202,"new_structures":96,"new_native_episodes":total,
            "cohort_sha256":pins["cohorts_sha256"],"results":results,"scientific":gates,"measurement_pass":True,
            "retention_pass":all(all(all(all(g.values()) for g in phases.values()) for phases in arms.values()) for arms in gates.values()),
            "learning_authorized":False}
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="results"},indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("prepare")
    for n in ("source","selection","archive","restored","reactivation","activated","reactivated","qualification",
              "previous_teacher","previous_held","previous_acquisition","opportunities","learning_requests","request_teacher",
              "request_held","request_evidence","previous_assimilation","previous_inherited","cohorts","output"):
        p.add_argument("--"+n,type=Path,required=True)
    m=sub.add_parser("measure")
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision","runtime","fresh","output"):
        m.add_argument("--"+n,type=Path,required=True)
    m.add_argument("--key",required=True);m.add_argument("--arm",required=True)
    c=sub.add_parser("compare")
    for n in ("fresh","measurements","output"):c.add_argument("--"+n,type=Path,required=True)
    a=parser.parse_args();{"prepare":prepare,"measure":measure,"compare":compare}[a.command](a)

if __name__=="__main__":main()
