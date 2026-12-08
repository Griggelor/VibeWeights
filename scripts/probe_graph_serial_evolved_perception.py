"""Actual encoder revision, rollback, cold restore, no native task execution."""
import json,sqlite3
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_evolved_perception import (plan_revision,commit_revision,EvolvedPerceptionRevision,
                                                  guard,HEAD,INGRESS_PIN)
from vibeweights.serial_shortest_ingress import pinned_teacher_payloads
from vibeweights.serial_perception_migration import encode
from vibeweights.reachability_protocol import encode as graph_payload
from probe_graph_serial_six_continuation import main
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_selection_readback import require,refusal,dbpin
from probe_graph_serial_persistent_revision import load

def registry_probes(registry):
    return [[int(k),*graph_payload(2,[(0,1)],0,1)] for k in registry]

def revise(a,prior,continuation,teacher,recomputed):
    ingress=load(a.actual_ingress,"report.json")
    require(ingress==recomputed and _hash(ingress)==INGRESS_PIN,"actual dev222 exact report")
    checkpoint=prior.checkpoint();before=dbpin(prior.live)
    event=plan_revision(prior,continuation,teacher,ingress,
            expected_continuation_sha256=a.actual_report_pin,expected_ingress_sha256=INGRESS_PIN,
            checkpoint_sha256=checkpoint,authority_sha256=_hash(["dev223-explicit-encoder-only",checkpoint,INGRESS_PIN]))
    pin=_hash(event);path=a.output/"live.sqlite";live=Cooperation(path)
    try:
        prior.live.db.backup(live.db)
        args=(live,prior,continuation,teacher,ingress,event)
        wrong=refusal(lambda:commit_revision(*args,expected_revision_sha256="0"*64),"exact authorized revision")
        baseline=dbpin(live)
        def deny(action,a,b,c,d):
            return sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and a==HEAD else sqlite3.SQLITE_OK
        live.db.set_authorizer(deny);aborted=False
        try:commit_revision(*args,expected_revision_sha256=pin)
        except sqlite3.DatabaseError:aborted=True
        finally:live.db.set_authorizer(None)
        require(aborted and dbpin(live)==baseline and guard(live.db)==event["source_guard"],
                "actual encoder atomic rollback")
        commit_revision(*args,expected_revision_sha256=pin)
        def restore(expected):
            return EvolvedPerceptionRevision(live,prior,continuation,teacher,ingress,expected_revision_sha256=expected)
        view=restore(pin);require(view.checkpoint()==pin,"actual encoder revision")
        duplicate=refusal(lambda:commit_revision(*args,expected_revision_sha256=pin),"exact baseline copy")
        stale=refusal(lambda:restore("0"*64),"exact event pin")
        live.close();live=Cooperation(path);view=restore(pin)
        payloads=pinned_teacher_payloads(teacher)
        unknown=refusal(lambda:encode(event["old_registry"],payloads[0]),"unknown symbol")
        historical=[json.loads(raw)["payload"] for raw, in prior.live.db.execute(
            "SELECT receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(prior.session,))]
        require(len(historical)==1346,"actual complete historical payload coverage")
        # Cover the full existing registry, including symbols absent from history.
        old_payloads=historical+registry_probes(event["old_registry"])
        old_parity=view.encode_many(old_payloads)==[encode(event["old_registry"],p) for p in old_payloads]
        new_vectors=view.encode_many(payloads)
        new_ok=all(z[17]==1. and sum(z)==1. for z in new_vectors)
        other=refusal(lambda:view.encode_many([[1000000,0]]),"unknown symbol")
        preserved=guard(live.db,extended=True)==event["source_guard"] and dbpin(prior.live)==before
        count=live.db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(prior.session,)).fetchone()[0]
        gates={"exact_actual_report":ingress==recomputed,"wrong_event_pin_refused":wrong,
               "atomic_rollback":aborted,"duplicate_revision_refused":duplicate,"wrong_restore_pin_refused":stale,
               "cold_restore":view.checkpoint()==pin,"old_unknown_refused":unknown,
               "old_encoding_parity":old_parity,"new_48_encoded":len(new_vectors)==48 and new_ok,
               "other_unknown_refused":other,"source_unchanged":preserved,
               "exact_1346_episodes":count==1346,"all_36_heads_preserved":len(prior.current_heads)==36,
               "cold_no_native_allocation":prior.resources()["resident_bytes"]==0}
        require(all(gates.values()),"actual evolved perception gates")
        result={"contract":"evolved-perception-revision-probe-v1","status":"COMPLETED","revision_pass":True,
                "revision":event,"revision_sha256":pin,"gates":gates,"prior_episodes":count,"native_episodes":0,
                "historical_encoder_parity_cases":len(historical),"registry_probe_cases":len(event["old_registry"]),
                "learning_authorized":False,"admission_authorized":False,"native_execution_authorized":False,
                "competence_deficit_established":False}
        _write(a.output/"report.json",result);print(json.dumps(result,indent=2))
    finally:live.close()

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,after=revise))
