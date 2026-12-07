"""Read-only replay of recorded dev235 experiment arithmetic and provenance.

No model calls; validates recorded evidence, not independent historical
application or native re-execution. All recorded material snapshots remain
non-admitted. Exact input report and evidence pins required.
"""
import argparse,json,math,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require,METRICS,ZERO
from vibeweights.social_serial_consent import verify_decisions
from vibeweights.serial_temporal_peer import NEW_OWNER,expanded_heads
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_perception_migration import encode
from vibeweights.serial_seven_local_learning import select,step
from vibeweights.serial_seven_social_experiment import schedule,causal,oracle_for
from probe_graph_serial_seventh_snapshot_preflight import snapshot
from probe_graph_serial_seven_assimilation_cohort import audit,expected
from probe_graph_serial_seven_material_snapshot import PINS,PROJECTED,COHORT,load_json

REPORT="058550c79af2bbe1ae915ba20acc08414e0e9557cb9719ec90f4e756f7b96bd7"
RECORDS="99583a6621a6b71ec46052647d73c58cedb7f0fc4eb0762a6ae73d77dae6fb53"

def audit_arm(arm,data,registry,bases,grant,report):
    name=arm["arm"];heads=dict(bases);g={**grant,"arm":name,"experiment_population_sha256":_hash([_hash(grant),name])}
    previous=_hash(g);require(previous==arm["grant_sha256"],"snapshot replay arm grant")
    require(len(arm["records"])==256,"snapshot replay exact arm size")
    totals=dict(ZERO);updates=[];workspace_count=0;transfers=0
    for s,row,envelope in zip(schedule(data),data["practice"]+data["held"],arm["records"]):
        r=envelope["record"];p=row["payload"];z=encode(registry,p);phase=s["phase"]
        require(r["previous_sha256"]==previous and _hash(r)==envelope["sha256"]
                and r["episode"]==s["episode"] and r["phase"]==phase and r["family"]==row["family"]
                and r["seed"]==s["seed"] and r["payload_sha256"]==s["payload_sha256"]==_hash(p)
                and r["initial_heads_sha256"]==_head_pin(heads),"snapshot replay exact record chain")
        chosen=select(heads,z,grant["owners"],seed=s["seed"],explore=phase=="practice")
        require(chosen==r["selection"],"snapshot replay exact local selection")
        ep_grant={**g,"episode":s["episode"],"current_heads_sha256":_head_pin(heads),
                  "previous_experiment_sha256":previous}
        usage=dict(ZERO)
        for i,a in enumerate(r["attempts"]):
            w=a["workspace"];spec=w["spec"];group=tuple(a["members"])
            require(_hash(w)==a["workspace_sha256"] and _hash(spec)==w["scope"]
                    and spec["owners"]==grant["owners"] and spec["eligible"]==a["members"]
                    and spec["payload_sha256"]==_hash(p) and spec["population_sha256"]==g["experiment_population_sha256"]
                    and spec["attempt"]==f"{i}-{_hash([_hash(ep_grant),name+'-'+s['episode'],group])}"
                    and spec["episode"]==name+"-"+s["episode"] and spec["session"]=="dev234-seven-experiment"
                    and set(w["grants"])==set(w["consumed"]) and w["resident_bytes"]==0,
                    "snapshot replay exact workspace scope")
            verify_decisions(a["consent"],w)
            require(set(a["contributions"])==set(group) and a["candidate"]==math.fsum(a["contributions"].values())
                    and a["usage"]["events"]==len(w["events"]) and a["usage"]["activation_bytes"]==w["published_bytes"]
                    and a["usage"]["owner_steps"]==len(group) and a["usage"]["subsets"]==a["usage"]["oracle_calls"]==1,
                    "snapshot replay contribution and resource binding")
            for k in METRICS:usage[k]+=a["usage"][k]
            workspace_count+=1;transfers+=len(w["consumed"])
        require(usage==r["actual"] and all(usage[k]<=r["planned"][k]<=grant["budget"][k] for k in METRICS),
                "snapshot replay resource envelope")
        truth=expected(p);require(truth==row["expected"],"snapshot replay independent label")
        c=causal(r["attempts"],chosen["members"],oracle_for(truth))
        require(c==r["causal"] and r["released"]==(c["candidate"] if c["full"]["verified"] else None)
                and r["correct"]==(r["released"]==([truth] if truth is not None else None)),"snapshot replay causal arithmetic")
        update=None
        if name=="plastic" and phase=="practice" and NEW_OWNER in chosen["members"]:
            heads[NEW_OWNER,""],update=step(heads[NEW_OWNER,""],z,c["activation_credit"][NEW_OWNER],
                                            episode=s["episode"],owner=NEW_OWNER,previous_sha256=previous)
            updates.append(update)
        require(update==r["update"] and _head_pin(heads)==r["final_heads_sha256"],"snapshot replay exact FP32 step")
        previous=envelope["sha256"]
        for k in METRICS:totals[k]+=usage[k]
    require(updates==arm["steps"] and totals==arm["actual"]==report["actual"]
            and previous==arm["final_experiment_sha256"]==report["final_experiment_sha256"]
            and _head_pin(heads)==arm["final_heads_sha256"]==report["final_heads_sha256"]
            and all(heads[k]==v for k,v in bases.items() if k!=(NEW_OWNER,"")),
            "snapshot replay exact final state")
    return {"episodes":256,"workspaces":workspace_count,"consumed_transfers":transfers,
            "recomputed_steps":len(updates),"final_heads_sha256":_head_pin(heads)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("revision","cohort","measured","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require(digest(a.revision)==PINS["revision"] and digest(a.cohort)==PINS["cohort"],"snapshot replay original archives")
    report=json.loads((a.measured/"report.json").read_text());evidence=json.loads((a.measured/"records.json").read_text())
    require(_hash(report)==REPORT and _hash(evidence)==RECORDS==report["evidence_sha256"]
            and report["experiment"]["assimilation_pass"] and all(report["experiment"]["scientific"].values())
            and report["source_unchanged"] and report["cold_released"],"snapshot replay actual exact measurement")
    data={p:load_json(a.cohort,"cohort/"+p+".json") for p in ("practice","held")}
    require(_hash(data)==COHORT,"snapshot replay actual mixed data")
    audit(data,load_json(a.cohort,"cohort/excluded.json"))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"live.sqlite"
        with zipfile.ZipFile(a.revision) as z:path.write_bytes(z.read("live.sqlite"))
        before=digest(path);db=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
        try:event,g,heads,steps,count=snapshot(db,load_json(a.revision,"report.json"))
        finally:db.close()
        bases=expanded_heads(heads,g["owners"]);require(_head_pin(bases)==PROJECTED,"snapshot replay original projected heads")
        arms={k:audit_arm(v,data,event["registry"],bases,evidence["grant"],report["experiment"]["arms"][k])
              for k,v in evidence["arms"].items()}
        require(digest(path)==before,"snapshot replay unchanged original source")
    result={"contract":"dev235-recorded-experiment-replay-v1","status":"COMPLETED","replay_pass":True,
            "source_report_sha256":REPORT,"source_records_sha256":RECORDS,"arms":arms,
            "recomputed_steps":sum(v["recomputed_steps"] for v in arms.values()),
            "episodes":sum(v["episodes"] for v in arms.values()),
            "workspaces":sum(v["workspaces"] for v in arms.values()),
            "consumed_transfers":sum(v["consumed_transfers"] for v in arms.values()),
            "native_forwards":0,"full_application_readback":False,"admission_authorized":False}
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",result);print(json.dumps(result,indent=2))

if __name__=="__main__":main()
