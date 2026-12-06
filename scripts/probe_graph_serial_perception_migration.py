"""Read-only actual source migration plan and cold-start collision evidence."""
import argparse,json
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_perception_migration import plan,encode
from vibeweights.serial_inherited_assimilation import capture_snapshot
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_learning_requests import PINS as CURRENT_PINS
from probe_graph_serial_reactivation_restore import AUTH
from probe_graph_serial_inherited_assimilation import SNAPSHOTS

PINS={
"paired-redundant-archive-a":"e8f0e174eec15d43d6f9a6e720b3247bb5334bc28a80e1cab43e0309a92bfe48",
"paired-redundant-archive-b":"ff57c01ffb63a745913d477c78df8d05c7dcb7abdd571469b616647ca13c6cc5",
"swapped-redundant-archive-a":"8fabfcfa2465c1591101251f18ebf1784c94c93f00118e5515dd67ad7084fa5e",
"swapped-redundant-archive-b":"3b586d1dcb7c7f464a388e440588916a08627266ba29613c0bb58c7a59f7506e"}
RECORDS="1e9c2c51274f84f9abb4a3551cf820588b62cdb20bbeebd2e63edeaa7bea2ee8"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("opportunities","assimilation","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=json.loads((a.assimilation/"report.json").read_text())
    records=json.loads((a.assimilation/"records.json").read_text())
    require(report["measurement_pass"] and not report["assimilation_pass"] and
        report["records_sha256"]==_hash(records)==RECORDS and report["episodes"]==5824,
        "perception actual dev200 negative preserved")
    results={};gates={};episodes=0
    for key in sorted(PINS):
        session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
        source=Cooperation(a.opportunities/f"{key}.sqlite")
        try:
            before=dbpin(source);kw={"expected_snapshot_sha256":SNAPSHOTS[key]}
            def read(**opts):return plan(source,session,checkpoint,AUTH[key],**{**kw,**opts})
            migration=read();snap=capture_snapshot(source,session,checkpoint,AUTH[key])
            reg=migration["registry"];old=migration["updated"];observed=migration["observed"]
            old_scores=all(all(h["weights"][reg[s]]==r["weights"][int(_hash(["leading-symbol-v1",int(s)])[:8],16)%32]
                for s in old) for h,r in zip(migration["heads"],snap["heads"],strict=True))
            new_zero=all(all(h["weights"][reg[s]]==0. for s in set(observed)-set(old)) for h in migration["heads"])
            collision={}
            for arm,rrs in records[key].items():
                host=Cooperation(a.assimilation/f"{key}-{arm}.sqlite")
                try:
                    rows=host.db.execute("SELECT episode,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",("assimilation200",)).fetchall()
                    require(len(rows)==208,"perception complete actual arm")
                    by_tag={22:[],23:[]};held=[]
                    for ep,raw,pin in rows:
                        rr=json.loads(raw);require(_hash(rr)==pin and rr["episode"]==ep,"perception actual arm receipt pin")
                        if ep.startswith("held-"):
                            held.append(pin)
                            if rr["payload"][0] in by_tag:by_tag[rr["payload"][0]].append(rr)
                    require(held==[r["receipt_sha256"] for r in rrs],"perception measured held receipt binding")
                    x,y=by_tag[22],by_tag[23];episodes+=len(rows)
                    require(len(x)==len(y)==16 and all(z["impulse"]==x[0]["impulse"] and z["scores"]==x[0]["scores"]
                        for z in x+y),"perception actual identical colliding scores")
                    collision[arm]={"scores":x[0]["scores"],"old22_correct":sum(z["verified"] for z in x),
                        "new23_correct":sum(z["verified"] for z in y),
                        "old22_members":sorted({tuple(z["members"]) for z in x}),
                        "new23_members":sorted({tuple(z["members"]) for z in y}),
                        "old22_forwards":sum(z["serial_causal"]["actual"]["native_forwards"] for z in x),
                        "new23_forwards":sum(z["serial_causal"]["actual"]["native_forwards"] for z in y)}
                finally:host.close()
            cg={"exact_independent_pin":_hash(migration)==PINS[key],"all_old_scores_exact":old_scores,
                "all_new_scores_neutral":new_zero,"six_distinct_slots":len(set(reg.values()))==len(reg)==6,
                "historical_collisions":migration["old_collisions"]=={"10":[22,23],"28":[21,99]},
                "deterministic":migration==read(),"forged_snapshot_refused":refusal(lambda:read(expected_snapshot_sha256="0"*64),"snapshot identity"),
                "unknown_refused":refusal(lambda:encode(reg,[76,1]),"unknown symbol"),
                "actual_cold_start_collision":collision["none"]["old22_correct"]==0 and collision["none"]["old22_members"]==[()]
                    and all(collision[s]["old22_members"]==[("learned",)] and collision[s]["old22_forwards"]==0
                        and collision[s]["new23_correct"]==16 for s in ("clone-trained","mutation-trained")),
                "immutable_source":dbpin(source)==before,"no_authority":not migration["runtime_changed"] and not migration["admission_authorized"]}
            _write(out/f"{key}-migration.json",migration);results[key]={"plan_sha256":_hash(migration),
                "registry":reg,"observed":observed,"updated":old,"collision_receipts":collision};gates[key]=cg
        finally:source.close()
    r={"contract":"serial-perception-migration-probe-v1","status":"COMPLETED","sources":4,
        "readback_episodes":episodes,"new_native_episodes":0,"source_records_sha256":RECORDS,
        "results":results,"gates":gates,"migration_plan_pass":all(all(g.values()) for g in gates.values()),
        "runtime_changed":False,"admission_authorized":False}
    _write(out/"report.json",r);print(json.dumps(r,indent=2))


if __name__=="__main__":main()
