"""Actual frozen interface baseline on exact measured encoder revision."""
import json,shutil,tempfile
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_evolved_perception import EvolvedPerceptionRevision,INGRESS_PIN
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_second_readout import SecondSkillCandidate,MAX_CHILD_BYTES
from vibeweights.serial_second_peer import SecondSkillPeer,NEW_OWNER
from vibeweights.serial_shortest_skill import checker,teacher
from vibeweights.serial_frozen_shortest_baseline import CONTRACT,inspect_groups,assess,classify,pair_discrimination
from probe_graph_serial_six_continuation import main,CHILD,SEAL
from probe_graph_serial_shortest_ingress import restore_readback,filepin
from probe_graph_serial_selection_readback import require,dbpin
from probe_graph_serial_persistent_revision import load

REVISION="05802a6f8d0a7464641dd7814e0a5e5bfbcbe16697633dc95adc4ddd5e1b79d6"
COHORT="56111da94d0f613ac3ae5ba419ce9c97077ddb803129fb25e81eacb5bc5c53f5"

def diagnose(a,prior,continuation,teacher_rows,recomputed,*,after=None,cold_after=None):
    require(after is None or cold_after is None,"baseline mutually exclusive callbacks")
    ingress=load(a.actual_ingress,"report.json")
    require(ingress==recomputed and _hash(ingress)==INGRESS_PIN,"baseline exact actual ingress")
    rev=load(a.actual_revision,"report.json")
    root=Path(__file__).resolve().parents[1]/"evidence"
    require(rev==load(root,"v08-dev223-evolved-perception-actual.json") and rev["revision_pass"]
            and rev["revision_sha256"]==REVISION==_hash(rev["revision"])
            and len(rev["gates"])==14 and all(rev["gates"].values()),"baseline exact accepted revision")
    pins=load(a.baseline_cohort,"pins.json");data=load(a.baseline_cohort,"diagnostics.json")
    require(pins==load(root,"v08-dev224-shortest-baseline-cohort-actual.json") and pins["status"]=="PREPARED"
            and pins["diagnostics_sha256"]==COHORT==_hash(data) and len(data)==104,"baseline exact diagnostic cohort")
    for row in data:
        require(row["payload"][0]==26 and teacher(row["payload"])==row["expected"]
                and checker(row["payload"],row["expected"]),"baseline independent evaluator labels")
    src=a.actual_revision/"live.sqlite";source_pin=filepin(src);prior_pin=prior.checkpoint()
    prior_guard=dbpin(prior.live);heads=dict(prior.current_heads);head_pin=_head_pin(heads)
    with tempfile.TemporaryDirectory(prefix="dev225-revision-") as tmp:
        dst=Path(tmp)/"live.sqlite";shutil.copyfile(src,dst);require(filepin(dst)==source_pin,"baseline exact revision copy")
        store=Cooperation(dst);store.db.execute("PRAGMA query_only=ON");store_guard=dbpin(store)
        app=prior.admission.view.app;child=None
        try:
            view=EvolvedPerceptionRevision(store,prior,continuation,teacher_rows,ingress,expected_revision_sha256=REVISION)
            require(view.event==rev["revision"] and view.checkpoint()==REVISION,"baseline cold revision restore")
            if cold_after is not None:
                # Admission is a cold metadata transaction, not a native probe.
                require(prior.resources()["resident_bytes"]==0,"baseline cold callback requires no resident material")
                result,traces=cold_after(a,prior,view)
                require(view.checkpoint()==REVISION and prior.checkpoint()==prior_pin
                        and dbpin(prior.live)==prior_guard and prior.current_heads==heads
                        and _head_pin(prior.current_heads)==head_pin and dbpin(store)==store_guard
                        and filepin(src)==source_pin and prior.resources()["resident_bytes"]==0,
                        "baseline cold callback unchanged historical source")
                result["source_unchanged"]=True;result["cold_released"]=True
                _write(a.output/"traces.json",traces)
                _write(a.output/"report.json",result);print(json.dumps(result,indent=2))
                return
            proof=load(a.qualification,"report.json");seal=load(a.staged,"sealed.json")
            child=SecondSkillCandidate(a.staged/"candidates"/proof["selected"],expected_sha256=CHILD,weight_budget_bytes=MAX_CHILD_BYTES)
            peer=SecondSkillPeer(NEW_OWNER,child,proof,seal,expected_report_sha256=_hash(proof),expected_seal_sha256=SEAL)
            require(app.prepare()["resident_bytes"]==792212,"baseline real old materials")
            peers={**app._pop.cores,peer.id:peer}
            require({o:p.artifact_sha256 for o,p in peers.items()}==prior.grant["owners"]
                    and sum(t.numel()*t.element_size() for t in child.t.values())==99284,"baseline real six materials")
            for p in peers.values():p.ready()
            grant={"contract":CONTRACT,"revision_sha256":REVISION,"prior_checkpoint_sha256":prior_pin,
                   "population_sha256":prior.grant["population_sha256"],"owners":prior.grant["owners"],
                   "heads_sha256":head_pin,"cohort_sha256":COHORT,"old_controls_sha256":_hash(prior.rows),
                   "encoder_sha256":view.event["impulse_sha256"],"budget":prior.grant["budget"],
                   "schedule":{**{f"new-{i}":_hash(r["payload"]) for i,r in enumerate(data)},
                               **{f"control-{i}":_hash(r["payload"]) for i,r in enumerate(prior.rows)}},
                   "scope":"frozen-external-all-subset-diagnostics","learning_authorized":False,
                   "population_episode_authorized":False,"admission_authorized":False}
            if after is not None:
                result,traces=after(a,prior,view,peers,data,grant)
                for p in peers.values():p.ready()
                app.release();child.t.clear()
                require(view.checkpoint()==REVISION and prior.checkpoint()==prior_pin
                        and dbpin(prior.live)==prior_guard and prior.current_heads==heads
                        and _head_pin(prior.current_heads)==head_pin and dbpin(store)==store_guard
                        and filepin(src)==source_pin and prior.resources()["resident_bytes"]==0 and not child.t,
                        "temporal latent actual source and heads unchanged")
                result["source_unchanged"]=True;result["cold_released"]=True
                _write(a.output/"traces.json",traces)
                _write(a.output/"report.json",result);print(json.dumps(result,indent=2))
                return
            records=[];controls=[]
            for i,row in enumerate(data):
                payload=row["payload"];y=2*row["expected"]-1
                result=inspect_groups(peers,heads,view.event["registry"],payload,
                                      episode=f"new-{i}",grant=grant,budget=grant["budget"])
                records.append(assess(result,lambda v,y=y:(v==(y,),float(v[0]==y))))
            for i,row in enumerate(prior.rows):
                result=inspect_groups(peers,heads,view.event["registry"],row["payload"],
                                      episode=f"control-{i}",grant=grant,budget=grant["budget"])
                controls.append(assess(result,prior.verifier(row["episode"],row["payload"])))
            for p in peers.values():p.ready()
            app.release();child.t.clear()
            new=classify(records);old=classify(controls)
            new['paired_discrimination']=pair_discrimination(data,records)
            require(new['paired_discrimination']['pairs']==48,'baseline exact 48 matched pairs')
            gates={"exact_revision":view.checkpoint()==REVISION,"actual_six_materials":len(peers)==6,
                   "complete_new_cases":new["cases"]==104,"complete_new_subsets":new["subset_attempts"]==6656,
                   "complete_old_controls":old["cases"]==8 and old["subset_attempts"]==512,
                   "positive_native_control":old["native_forwards"]>0 and old["verified_candidates"]>0,
                   "neutral_slot":all(v[0][17]==0. for v in heads.values()),
                   "no_head_changes":prior.current_heads==heads and _head_pin(prior.current_heads)==head_pin,
                   "source_unchanged":dbpin(prior.live)==prior_guard and prior.checkpoint()==prior_pin,
                   "revision_unchanged":dbpin(store)==store_guard and filepin(src)==source_pin,
                   "cold_released":prior.resources()["resident_bytes"]==0 and not child.t,
                   "no_intrinsic_deficit_claim":new["intrinsic_weight_deficit_established"] is False}
            require(all(gates.values()),"actual frozen baseline technical gates")
            evidence={"new":records,"old_controls":controls}
            report={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
                    "grant":grant,"grant_sha256":_hash(grant),"gates":gates,"new":new,"old_controls":old,
                    "records_sha256":_hash(evidence),"actual_population_episodes":0,
                    "learning_authorized":False,"admission_authorized":False,"new_skill_claimed":False}
            _write(a.output/"records.json",evidence);_write(a.output/"report.json",report);print(json.dumps(report,indent=2))
        finally:
            app._release_material()
            if child is not None:child.t.clear()
            store.close()

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,after=diagnose))
