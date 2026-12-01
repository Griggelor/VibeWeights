"""Read-only dev102 exposure and learnability diagnosis over exact archived receipts.

No model calls, no new oracle evaluations, no training or selection. Existing
multiport evidence eligibility is deliberately not weakened. Held labels are
not read by this diagnostic.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sqlite3
import tempfile

from scripts.verify_research_archive import LIMIT, members, sha, verify
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights import social_revisions
from vibeweights.multiport_usage import _eligible
from vibeweights.local_learning import MIN_PER_CLASS

OWNER="o0"
SESSION="s"
ORACLE="olmicro-practice-v1"


def rows(db):
    return db.execute(
        "SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 "
        "WHERE session=? ORDER BY rowid LIMIT 3237",(SESSION,)).fetchall()


def receipt(row):
    ep,spec,raw,digest=row
    r=json.loads(raw)
    if (_hash(r)!=digest or r["session"]!=SESSION or r["episode"]!=ep
        or r["spec_sha256"]!=spec or r["contract"]!="social-episodes-v1"):
        raise ContractError("diagnosis receipt integrity")
    return r


def audit_branch(db, origin, practice_hashes, expected, *, has_owner):
    actual=rows(db)
    if (len(origin)!=3044 or len(actual)!=3236 or len(practice_hashes)!=192
        or actual[:3044]!=origin):
        raise ContractError("diagnosis exact historical prefix")
    chain=social_revisions.history(db,SESSION)
    if not chain or (OWNER in chain[-1][0]["cores"])!=has_owner:
        raise ContractError("diagnosis population identity")
    counts=Counter()
    rewards=Counter()
    solo=Counter()
    exposure=Counter()
    score=[]
    updates=[]
    labels=[{}, {}, {}]
    joint_payloads={}
    conflicts=Counter()
    for i,row in enumerate(actual[3044:]):
        r=receipt(row)
        if (r["episode"]!=f"olmicro-practice-{i}" or r["oracle_id"]!=ORACLE
            or _hash(r["payload"])!=practice_hashes[i] or "selection_intervention" in r):
            raise ContractError("diagnosis practice boundary")
        rev,_=social_revisions.historical(chain,r)
        if (OWNER in rev["cores"])!=has_owner:
            raise ContractError("diagnosis owner admission")
        counts["cases"]+=1
        counts["verified"]+=int(r["verified"])
        evaluated=OWNER in r.get("evaluated_members",r["members"])
        if has_owner:
            z=r["scores"][OWNER]
            if not math.isfinite(z):raise ContractError("diagnosis activation score")
            score.append(z)
            counts["self_activated"]+=int(OWNER in r["self_activated"])
            counts["shots"]+=int(OWNER in r["shot_ids"])
            counts["evaluated"]+=int(evaluated)
            counts["retained"]+=int(OWNER in r["members"])
            counts["verified_positive"]+=int(r["verified"] and r["marginal"].get(OWNER,0)>0)
            counts["joint_positive"]+=int(r["verified"] and r["marginal"].get(OWNER,0)>0
                and any(k!=OWNER and v>0 for k,v in r["marginal"].items()))
            cold=r.get("cold_shots",{})
            exposure["slots"]+=cold.get("slots",0)
            exposure["requests"]+=int(any(v["owner"]==OWNER for v in cold.get("requests",[])))
            exposure["grants"]+=int(cold.get("selected")==OWNER)
            for e in r["events"]:
                if e["kind"]=="INVITE" and e.get("peer")==OWNER:exposure["invitations"]+=1
            if evaluated:
                isolated=r["isolated_activation"]
                v=isolated["utility_delta"][OWNER]
                solo["positive" if v>1e-12 else "negative" if v< -1e-12 else "neutral"]+=1
                proposals=r["proposal_coordination"]["evaluated"][OWNER]
                counts["zero_proposals"]+=int(not any(proposals))
                counts["multiport_proposals"]+=int(sum(x!=0 for x in proposals)>1)
                local=[u for u in r["updates"] if u["owner"]==OWNER and u["peer"]==""]
                if len(local)!=1 or local[0]["reward"]!=isolated["credit"][OWNER]:
                    raise ContractError("diagnosis self-credit provenance")
                u=local[0];rewards[str(u["reward"])]+=1
                updates.append({"episode":r["episode"],"receipt_sha256":row[3],
                    "solo_delta":v,"reward":u["reward"],"before":u["before"],"after":u["after"]})
        # Same conservative contract as existing local multiport learning;
        # no new rule and no held rows. Full-vector labels and distinct
        # segment coverage are diagnostics, not a fit or admission decision.
        source=_eligible(chain,SESSION,ORACLE,r["episode"],row[1:])
        if source is not None:
            tokens,release,_=source
            counts["eligible_cooperation"]+=1
            key=tuple(tuple(t) for t in tokens)
            y=tuple(release)
            if key in joint_payloads and joint_payloads[key]!=y:
                conflicts["full_payload"]+=1
            joint_payloads[key]=y
            for port,(x,v) in enumerate(zip(tokens,release)):
                if not v:continue
                if x in labels[port] and labels[port][x]!=v:conflicts[str(port)]+=1
                labels[port][x]=v
    if counts["verified"]!=expected["passed"]:
        raise ContractError("diagnosis report practice parity")
    for a,b in (("evaluated","evaluated"),("self_activated","self_activated"),("shots","shots"),
                ("verified_positive","positive"),("joint_positive","joint_positive")):
        if counts[a]!=expected[OWNER][b]:raise ContractError("diagnosis report owner parity")
    coverage=[]
    for port,bank in enumerate(labels):
        neg=sum(v==-1. for v in bank.values());pos=sum(v==1. for v in bank.values())
        coverage.append({"port":port,"negative":neg,"positive":pos,
            "existing_min_per_class":MIN_PER_CLASS,
            "minimum_coverage_met":min(neg,pos)>=MIN_PER_CLASS and not conflicts[str(port)]})
    return {"counts":dict(counts),"solo_delta":dict(solo),"reward_counts":dict(rewards),
        "exposure":dict(exposure),"activation_score_range":[min(score),max(score)] if score else None,
        "own_updates":updates,"eligible_unique_payloads":len(joint_payloads),
        "port_coverage":coverage,"label_conflicts":dict(conflicts),
        "fit_performed":False}


def diagnose(path,pin):
    check=verify(path,pin)
    outer=members(path.read_bytes(),{"checkpoint.zip","checkpoint-receipt.json","report.json"})
    files=members(outer["checkpoint.zip"])
    manifest=json.loads(files["checkpoint.json"])
    report=json.loads(outer["report.json"])
    arm=report["arm"]
    if (manifest["metadata"]["round"]!=102 or manifest["metadata"]["arm"]!=arm
        or manifest["metadata"]["branches"]!={k:v["source_after"] for k,v in report["branches"].items()}):
        raise ContractError("diagnosis checkpoint identity")
    practice=report["practice_sha256"]
    result={}
    with tempfile.TemporaryDirectory() as tmp:
        def read_db(name):
            target=Path(tmp)/name
            target.write_bytes(files[name])
            return sqlite3.connect(target.as_uri()+"?mode=ro&immutable=1",uri=True)
        origin=read_db("origin.sqlite")
        try:
            prefix=rows(origin)
            for r in prefix:receipt(r)
        finally:origin.close()
        for label in ("control","olmicro"):
            db=read_db(label+".sqlite")
            try:
                result[label]=audit_branch(db,prefix,practice,report["branches"][label]["practice"],
                                          has_owner=label=="olmicro")
            finally:db.close()
            if sha((Path(tmp)/(label+".sqlite")).read_bytes())!=sha(files[label+".sqlite"]):
                raise ContractError("diagnosis source mutated")
    return {"arm":arm,"archive":check,"branches":result,"practice_sha256":practice}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pins",type=Path,required=True)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    pins=json.loads(a.pins.read_text())
    if pins["contract"]!="research-checkpoint-archive-v1" or pins["tag"]!="research-checkpoints-dev102":
        raise ContractError("diagnosis archive pins")
    reports=[diagnose(a.directory/v["name"],v) for v in pins["artifacts"]]
    if (len(reports)!=2 or {r["arm"] for r in reports}!={"recall_training","no_recall_training"}
        or reports[0]["practice_sha256"]!=reports[1]["practice_sha256"]):
        raise ContractError("diagnosis matched histories")
    result={"contract":"olmicro-exposure-diagnosis-v1","status":"COMPLETED","reports":reports,
            "held_used_for_training":False,"model_calls":0,"fit_performed":False}
    text=json.dumps(result,indent=2,sort_keys=True,allow_nan=False)
    a.output.write_text(text+"\n",encoding="utf-8")
    print(text)
    return 0


if __name__=="__main__":raise SystemExit(main())
