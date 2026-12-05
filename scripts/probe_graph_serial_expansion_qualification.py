"""Actual prospective four-owner qualification, no production admission.

Technical reuse of exact dev172 historical odd held cases, independently
disjoint from the reproduced parent's qualification and practice. No new
scientific generalization claim and no new graph structures.
"""
import argparse,json,shutil
from pathlib import Path
from types import SimpleNamespace
import torch

from vibeweights.coalition import Cooperation
from vibeweights.managed_serial_application import ManagedSerialApplication,qualify,IMPULSE,_boundary,_size,_release
from vibeweights.serial_expansion_qualification import qualify_serial_expansion,read_serial_expansion
from vibeweights.serial_expansion_staging import describe_expansion_candidate,prepare_expansion_candidate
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

CONTRACT="serial-expansion-qualification-evidence-v1"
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
            parent_source=_boundary(db.db,order,app._spec);resources=app.resources()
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
            audit=Cooperation(root/f"audit-{order}.sqlite")
            try:
                future=SimpleNamespace(cores={**app._pop.cores,"b":candidate},credit_policy=FOUR_POLICY)
                newcap=cap+_size(candidate);newbudget=caps(future,cohort)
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
                fresh=next(r for r in data["held"] if r["size"] and not r["size"]%2)
                v.set(fresh);app.run("parent-fresh",fresh["payload"],learn=False)
                refuse(lambda:read_serial_expansion(app,audit,candidate,proof["sha256"]),"stale proof")
                results[order]={"proof":proof["sha256"],"parent_source":parent_source,"receivers":record["receivers"],
                    "qualification_cases":len(cohort),"actual_receipts":len(record["receipt_pins"]),"required_bytes":newcap,
                    "planned":record["planned"]}
                records[order]=record["receipt_pins"]
                gates[order]={"cold_staging_cap_refusal":True,"independent_exact_cap_staging":True,"preflight_refusals":True,"positive_actual_qualification":True,"original_competence_retained":True,
                    "parent_unchanged":True,"corrupt_proof_refused":True,"stale_proof_refused":True}
            finally:audit.close();_release([candidate]);app.release()
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"new_graphs":0,"cases":48,"assignments":2,
        "dataset_sha256":_hash(cohort),"records_sha256":_hash(records),"results":results,"gates":gates,
        "qualification_contract_pass":all(all(g.values()) for g in gates.values()),
        "scope":"historical technical disjoint cohort and actual prospective proof; no production admission or fresh generalization claim"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
