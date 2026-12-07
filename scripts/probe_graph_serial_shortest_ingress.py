"""Read back exact completed dev220 artifact; no new native episode."""
import hashlib,json,shutil,tempfile
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_six_continuation import SixContinuation,plan_continuation
from vibeweights.serial_six_plasticity import MUTABLE
from vibeweights.serial_shortest_ingress import (checked_continuation,plan_shortest_ingress,
                                                COHORT_SHA256,TEACHER_SHA256)
from probe_graph_serial_six_continuation import main,bind_episode_verifier
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import dbpin,require
from probe_graph_serial_opportunity import verifier

def filepin(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def restore_readback(a,learned219,diagnostics,*,after=None):
    report=load(a.actual_continuation,"report.json")
    segments=checked_continuation(report,a.actual_report_pin)
    require(report["paired_proof_sha256"]==a.expected_paired_sha256
            and report["prior_checkpoint_sha256"]==learned219.checkpoint()
            and report["initial_heads_sha256"]==_head_pin(learned219.current_heads),
            "shortest ingress actual dev219 ancestor")
    pins=load(a.shortest_cohort,"pins.json")
    require(pins["contract"]=="serial-odd-shortest-path-v1" and pins["status"]=="PREPARED"
            and pins["data_sha256"]==COHORT_SHA256 and pins["teacher_sha256"]==TEACHER_SHA256
            and pins["teacher_cases"]==48 and pins["new_structures"]==56
            and pins["native_episodes"]==0 and pins["learning_authorized"] is False
            and pins["admission_authorized"] is False,
            "shortest ingress actual preregistered cohort")
    # Do not load held.json: transport proposal sees teacher payloads only.
    teacher=load(a.shortest_cohort,"teacher.json")
    source_paths=[a.actual_continuation/f"segment-{s['ordinal']}.sqlite" for s in segments]
    require(all(p.is_file() for p in source_paths),"shortest ingress actual segment files required")
    before=[filepin(p) for p in source_paths]
    stores=[];store_guards=[];parent=learned219
    with tempfile.TemporaryDirectory(prefix="dev222-exact-readback-") as tmp:
        try:
            for src,proof in zip(source_paths,segments):
                ordinal=proof["ordinal"];dest=Path(tmp)/src.name
                shutil.copyfile(src,dest)
                require(filepin(dest)==filepin(src),"shortest ingress exact byte copy")
                store=Cooperation(dest);stores.append(store)
                store.db.execute("PRAGMA query_only=ON")
                store_guards.append(dbpin(store))
                rr=[{"episode":f"dev220-segment-{ordinal}-{i}","payload":case["payload"],
                     "seed":220000+100*ordinal+i,"learn":i<2} for i,case in enumerate(diagnostics)]
                score=bind_episode_verifier({x["episode"]:case for x,case in zip(rr,diagnostics)},
                                             verifier,"shortest ingress exact predecessor payload")
                prior_pin=parent.checkpoint()
                authority=_hash(["dev220-explicit-successor",ordinal,prior_pin,a.expected_paired_sha256])
                vpin=_hash(["dev220-independent-repeat-verifier",ordinal,_hash(diagnostics)])
                grant=plan_continuation(parent,rr,mutable_owners=list(MUTABLE),
                        expected_prior_checkpoint_sha256=prior_pin,authority_sha256=authority,
                        verifier_sha256=vpin,oracle_id=f"six220-{ordinal}")
                require(grant==proof["grant"] and _hash(grant)==proof["grant_sha256"],
                        "shortest ingress exact measured successor grant")
                parent=SixContinuation(store,parent,rr,grant,expected_grant_sha256=proof["grant_sha256"],
                        verifier_sha256=vpin,verifier=score,expected_checkpoint_sha256=proof["checkpoints"]["final"])
                require(parent.checkpoint()==proof["checkpoints"]["final"]
                        and _head_pin(parent.current_heads)==proof["final_heads_sha256"]
                        and parent.count==8 and parent.steps==proof["actual_head_updates"],
                        "shortest ingress exact measured successor state")
            result=plan_shortest_ingress(parent,report,teacher,expected_report_sha256=a.actual_report_pin,
                                         expected_checkpoint_sha256=segments[-1]["checkpoints"]["final"])
            require([dbpin(x) for x in stores]==store_guards and [filepin(p) for p in source_paths]==before,
                    "shortest ingress exact unchanged actual and copied stores")
            result["actual_segment_files_sha256"]=before
            result["actual_segment_stores_unchanged"]=True
            if after is None:
                _write(a.output/"report.json",result);print(json.dumps(result,indent=2))
            else:
                after(a,parent,report,teacher,result)
                require([dbpin(x) for x in stores]==store_guards and [filepin(p) for p in source_paths]==before,
                        "shortest revision unchanged predecessor stores")
        finally:
            for store in reversed(stores):store.close()

if __name__=="__main__":main(readback=restore_readback)
