"""Technical actual proof-bound three-to-four revision, frozen retention and old replay."""
import argparse,json,shutil
from pathlib import Path
from types import SimpleNamespace
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import ManagedSerialApplication,qualify,IMPULSE,_boundary,_size,_release
from vibeweights.serial_expansion_qualification import qualify_serial_expansion,read_serial_expansion
from vibeweights.serial_expansion_staging import describe_expansion_candidate,prepare_expansion_candidate
from vibeweights.serial_expansion_admission import admit_serial_expansion
from vibeweights.managed_expanded_serial import ExpandedSerialApplication
from vibeweights.social_serial_context import impulse
from vibeweights.managed_serial_application import _episode
from vibeweights.social_serial import CONTEXT_POLICY,FOUR_POLICY,diagnostic_budget,METRICS
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.social_revisions import history
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_managed_serial import fixtures,require,refuse
from probe_graph_social_serial_context import Verifier

CONTRACT="managed-expanded-serial-evidence-v1"
MANAGED_PIN="a7b01b0de34475f1bf12bb40be7b86cc58dcdabce7490377d3c71db449c5ca2e"


def caps(pop,rows):
    budgets=[diagnostic_budget(pop,r["payload"],sorted(pop.cores)) for r in rows]
    return {"contract":budgets[0]["contract"],**{k:max(b[k] for b in budgets) for k in METRICS}}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    print("expansion qualification fixture reconstruction",flush=True)
    data=fixtures();require(_hash(data)==MANAGED_PIN,"expansion exact dev172 corpus")
    cohort=[r for r in data["held"] if r["size"]%2]
    require(len(cohort)==48,"expansion technical cohort");_write(root/"fixtures.json",cohort)
    wsp=root/"wsp"
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        dest=wsp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.wsp_source/name,dest)
    gp=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    db=Cooperation(root/"social.sqlite");v=Verifier();results={};gates={};records={}
    try:
        for order,p,q,mode in (("paired-redundant","a","z","paired"),("swapped-redundant","z","a","swapped")):
            print("expansion qualification",order,flush=True)
            g=GraphNativeCore(root/"graph",expected_sha256=gp,count=3);g.assert_live()
            cores=[ContextGraphPeer("g",g)]
            def receiver(owner,kind,suffix):
                w=LoopedParityCore(wsp,device="cpu");path=root/f"{order}-{suffix}"
                pin=bridge_stage(path,w,kind);return ContextWspPeer(owner,w,Stitch(path,expected_sha256=pin,receiver=w))
            cores.extend([receiver(p,"paired","paired"),receiver(q,"swapped","swapped")])
            parent=SimpleNamespace(cores={c.id:c for c in cores},credit_policy=CONTEXT_POLICY)
            cap=sum(_size(c) for c in cores);budget=caps(parent,[r for rs in data.values() for r in rs])
            original=qualify(db,order,material_root=root,cores=cores,cases=[r["payload"] for r in data["qualification"]],
                weight_budget_bytes=cap,serial_budget=budget)
            require(original["qualified"],"expansion parent qualification")
            _release(cores)
            app=ManagedSerialApplication(db,order,material_root=root,materials=original["materials"],qualification_sha256=original["sha256"],
                oracle=v,oracle_id="expansion",verifier_sha256="9"*64,weight_budget_bytes=cap,serial_budget=budget,empty_shots=2)
            app.prepare()
            for i,row in enumerate(data["practice"]):
                v.set(row);seed=int(_hash(["managed-serial-practice-v1",i])[:16],16)%2**63
                app.run(f"practice-{i}",row["payload"],learn=True,seed=seed)
            parent_source=_boundary(db.db,order,app._spec);resources=app.resources();parent_checkpoint=app.checkpoint()
            # Existing pinned reference material, independent allocation.
            # No extra receiver construction before the projected cap.
            template=next(r for r in app._materials if r["id"]==(p if mode=="paired" else q))
            descriptor=describe_expansion_candidate(app,"b",receiver_root=template["root"],
                bridge_root=template["bridge_root"],bridge_sha256=template["bridge_sha256"])
            projected=descriptor["required_bytes"]
            refuse(lambda:prepare_expansion_candidate(app,descriptor,weight_budget_bytes=projected-1),"projected weight cap")
            require(_boundary(db.db,order,app._spec)==parent_source and app.resources()==resources,
                "expansion staging cap refusal preserves parent")
            candidate=prepare_expansion_candidate(app,descriptor,weight_budget_bytes=projected)
            require(candidate.receiver is not app._pop.cores[template["id"]].receiver and
                candidate.bridge is not app._pop.cores[template["id"]].bridge and
                cap+_size(candidate)==projected,"expansion independent exact-cap staging")
            audit=Cooperation(root/f"audit-{order}.sqlite");grown=None;expanded=None;admitted=False
            try:
                future=SimpleNamespace(cores={**app._pop.cores,"b":candidate},credit_policy=FOUR_POLICY)
                newcap=cap+_size(candidate);newbudget=caps(future,data["held"])
                suite={"contract":newbudget["contract"],**{k:newbudget[k]*len(cohort) for k in METRICS}}
                cases=[r["payload"] for r in cohort]
                opts={"weight_budget_bytes":newcap,"serial_budget":newbudget,"suite_budget":suite}
                def run(**overrides):return qualify_serial_expansion(app,audit,candidate,cases,**{**opts,**overrides})
                refuse(lambda:run(weight_budget_bytes=newcap-1),"diagnostic weight cap")
                refuse(lambda:run(serial_budget={**newbudget,"subsets":15}),"episode budget exceeded")
                refuse(lambda:run(suite_budget={**suite,"subsets":0}),"suite budget exceeded")
                overlap=[data["qualification"][0]["payload"],*cases[1:]]
                refuse(lambda:qualify_serial_expansion(app,audit,candidate,overlap,**opts),"qualification overlap")
                shared=ContextWspPeer("b",app._pop.cores[p].receiver,app._pop.cores[p].bridge)
                refuse(lambda:qualify_serial_expansion(app,audit,shared,cases,**opts),"independent receiver material")
                require(not audit.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name<>'cooperation_v1'").fetchone()
                    and _boundary(db.db,order,app._spec)==parent_source,"expansion preflight no audit or parent mutation")
                proof=run();record=proof["record"]
                require(record["qualified"],"expansion positive actual qualification")
                require(read_serial_expansion(app,audit,candidate,proof["sha256"])==record,"expansion exact proof reread")
                want={"21":sorted([p,"b"]) if mode=="paired" else [p],
                    "22":sorted([q,"b"]) if mode=="swapped" else [q]}
                require(record["receivers"]==want,"expansion actual original competence and redundant candidate")
                require(_boundary(db.db,order,app._spec)==parent_source and app.resources()==resources and
                    history(db.db,order)==[(app._spec,_hash(app._spec))],"expansion parent unchanged")
                qs=record["qualification_session"]
                old=audit.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode='qual-0'",(qs,)).fetchone()[0]
                audit.db.execute("UPDATE social_episodes_v1 SET receipt='{}' WHERE session=? AND episode='qual-0'",(qs,));audit.db.commit()
                refuse(lambda:read_serial_expansion(app,audit,candidate,proof["sha256"]),"actual episode pin")
                audit.db.execute("UPDATE social_episodes_v1 SET receipt=? WHERE session=? AND episode='qual-0'",(old,qs));audit.db.commit()
                require(read_serial_expansion(app,audit,candidate,proof["sha256"])==record,"expansion restored audit proof")
                # Admission is a separate explicit action after actual proof.
                # All existing learning records must remain byte-identical.
                def heads():
                    return db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(order,)).fetchall()
                def episodes():
                    return db.db.execute("SELECT * FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(order,)).fetchall()
                old_heads=heads();old_episodes=episodes()
                opts2={"weight_budget_bytes":newcap,"serial_budget":newbudget}
                refuse(lambda:admit_serial_expansion(app,audit,candidate,proof["sha256"],
                    **{**opts2,"weight_budget_bytes":newcap-1}),"production weight cap")
                require(_boundary(db.db,order,app._spec)==parent_source and heads()==old_heads and episodes()==old_episodes,
                    "serial admission cap rollback")
                result=admit_serial_expansion(app,audit,candidate,proof["sha256"],**opts2);grown=result["population"];admitted=True
                chain=history(db.db,order)
                require(len(chain)==2 and chain[0]==(app._spec,_hash(app._spec)) and chain[1][0]==grown.spec
                    and heads()==old_heads and episodes()==old_episodes and grown._head(order,"b","")[1:]==(0,""),
                    "serial admission exact preserved history and new zero head")
                first=data["practice"][0];v.set(first);calls=v.calls
                refuse(lambda:app.run("practice-0",first["payload"],learn=True,seed=int(_hash(["managed-serial-practice-v1",0])[:16],16)%2**63),
                    "population changed")
                seed=int(_hash(["managed-serial-practice-v1",0])[:16],16)%2**63
                old=grown.run(order,"practice-0",impulse(first["payload"],"histogram"),first["payload"],v,
                    oracle_id="expansion",learn=True,recall=True,empty_shots=2,seed=seed,serial_budget=budget)
                prior,oldsha=_episode(db.db,order,"practice-0",app._spec)
                require(old["historical"] and {k:v for k,v in old.items() if k!="historical"}==prior and v.calls==calls
                    and heads()==old_heads and episodes()==old_episodes,"serial admission exact old-policy replay")
                # Historical even held and unsupported cases, never in the
                # parent practice or prospective odd qualification cohort.
                held=[r for r in data["held"] if not r["size"]%2];counts={};pins=[]
                require(len(held)==64,"serial admission technical held allocation")
                for i,row in enumerate(held):
                    v.set(row);ep=f"expanded-{i}"
                    rr=grown.run(order,ep,impulse(row["payload"],"histogram"),row["payload"],v,
                        oracle_id="expansion",learn=False,recall=True,serial_budget=newbudget)
                    wanted=[] if row["expected"] is None else sorted(["g",p if row["family"]=="reachable" else q])
                    correct=rr["members"]==wanted and rr["released"]==(None if row["expected"] is None else [row["expected"]])
                    s=counts.setdefault(row["family"],{"cases":0,"joint":0});s["cases"]+=1;s["joint"]+=correct
                    require(rr["population_sha256"]==chain[1][1] and "b" not in rr["members"] and not rr["updates"]
                        and not rr["shot_ids"],"serial admission frozen retained population")
                    if row["expected"] is None:require(rr["serial_causal"]["actual"]["native_forwards"]==0,"serial admission unsupported work")
                    pins.append(_hash({k:v for k,v in rr.items() if k!="historical"}))
                require(heads()==old_heads and episodes()[:len(old_episodes)]==old_episodes,"serial admission immutable history")
                # Verify event and copied proof binding fail closed.
                eventraw=db.db.execute("SELECT event FROM social_serial_expansion_v1 WHERE session=?",(order,)).fetchone()[0]
                db.db.execute("UPDATE social_serial_expansion_v1 SET event='{}' WHERE session=?",(order,));db.db.commit()
                refuse(lambda:history(db.db,order),"revision event integrity")
                db.db.execute("UPDATE social_serial_expansion_v1 SET event=? WHERE session=?",(eventraw,order));db.db.commit()
                require(history(db.db,order)==chain,"serial admission restored event")
                # Release every original execution object, then restore
                # solely from both persistent journals and pinned material.
                _release(grown.cores.values());grown=None
                coldopts={"audit":audit,"material_root":root,"oracle":v,"oracle_id":"expansion","verifier_sha256":"9"*64}
                refuse(lambda:ExpandedSerialApplication(db,order,parent_checkpoint_sha256=parent_checkpoint,
                    weight_budget_bytes=newcap-1,**coldopts),"projected weight cap")
                expanded=ExpandedSerialApplication(db,order,parent_checkpoint_sha256=parent_checkpoint,
                    weight_budget_bytes=newcap,**coldopts)
                require(expanded.resources()["resident_bytes"]==0,"expanded serial cold construction")
                pin=expanded.checkpoint()
                expanded=ExpandedSerialApplication.restore(db,order,pin,**coldopts)
                require(expanded.resources()["resident_bytes"]==0,"expanded serial cold restore")
                v.set(first);calls=v.calls
                refuse(lambda:expanded.run("practice-0",first["payload"],learn=True,seed=seed),"explicit preparation required")
                require(v.calls==calls,"expanded serial cold refusal no oracle")
                # Corrupt the separate actual audit before preparing.
                qs=record["qualification_session"]
                old=audit.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode='qual-0'",(qs,)).fetchone()[0]
                audit.db.execute("UPDATE social_episodes_v1 SET receipt='{}' WHERE session=? AND episode='qual-0'",(qs,));audit.db.commit()
                refuse(lambda:expanded.prepare(),"actual episode pin")
                require(expanded.resources()["resident_bytes"]==0,"expanded serial audit refusal before load")
                audit.db.execute("UPDATE social_episodes_v1 SET receipt=? WHERE session=? AND episode='qual-0'",(old,qs));audit.db.commit()
                require(expanded.prepare()["resident_bytes"]==newcap,"expanded serial exact reconstructed residency")
                v.set(first);calls=v.calls
                replay=expanded.run("practice-0",first["payload"],learn=True,seed=seed)
                require(replay["historical"] and replay["receipt_sha256"]==oldsha and v.calls==calls,
                    "expanded serial old historical replay")
                last=held[-1];v.set(last)
                replay4=expanded.run(f"expanded-{len(held)-1}",last["payload"])
                require(replay4["historical"] and replay4["receipt_sha256"]==pins[-1] and v.calls==calls,
                    "expanded serial new historical replay")
                fresh=next(r for r in held if r["expected"] is not None);v.set(fresh)
                rr=expanded.run("restart-fresh",fresh["payload"])
                require(rr["verified"] and rr["output"]==[fresh["expected"]] and not rr["historical"] and v.calls>calls,
                    "expanded serial fresh restart result")
                require(heads()==old_heads and episodes()[:len(old_episodes)]==old_episodes,"expanded serial preserved head/episode prefix")
                newpin=expanded.checkpoint();require(expanded.release()["resident_bytes"]==0,"expanded serial explicit release")
                refuse(lambda:ExpandedSerialApplication.restore(db,order,pin,**coldopts),"stale checkpoint boundary")
                restored=ExpandedSerialApplication.restore(db,order,newpin,**coldopts)
                require(restored.resources()["resident_bytes"]==0,"expanded serial new cold checkpoint")
                results[order]={"proof":proof["sha256"],"revision":result["sha256"],"parent_source":parent_source,
                    "parent_checkpoint":parent_checkpoint,"checkpoint":newpin,"restart_receipt":rr["receipt_sha256"],
                    "population":chain[1][1],"required_bytes":newcap,"held":counts,"old_receipt":oldsha}
                records[order]={"qualification":record["receipt_pins"],"held":pins}
                gates[order]={"cold_restore":True,"audit_corruption_before_load":True,"weight_cap_before_load":True,
                    "old_and_new_replay":True,"fresh_restart":True,"stale_checkpoint_refused":True,"explicit_release":True,
                    "preflight_and_qualification":True,"production_cap_refused":True,"history_preserved":True,
                    "old_handle_refused":True,"old_policy_replay":True,"candidate_zero_head":True,
                    "event_corruption_refused":True,"retained_joint":all(s["joint"]==s["cases"] for s in counts.values())}
            finally:
                if expanded is not None:
                    if expanded._pop is not None:expanded.release()
                elif grown is not None:_release(grown.cores.values())
                elif not admitted:_release([candidate]);app.release()
                audit.close()
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"new_graphs":0,"cases":48,"assignments":2,
        "dataset_sha256":_hash(cohort),"records_sha256":_hash(records),"results":results,"gates":gates,
        "expanded_checkpoint_pass":all(all(g.values()) for g in gates.values()),
        "scope":"managed cold restore of both revision histories and independent proof, historical technical cases; no new candidate learning/generalization claim"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
