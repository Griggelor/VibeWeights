"""Managed three-competence graph native application, qualified and restored."""
import argparse
import json
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.fixture_memo import memoized_fixture
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,TASK_TAGS,graph_part
from vibeweights.graph_native_qualification import qualify,read_qualification,expected,bind_qualified_population
from vibeweights.graph_continual_competence import WEIGHT_BYTES
from vibeweights.majority_curriculum import draw_rows
from vibeweights.continual_graph_experiment import draw_second
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_buffer_budget import exact_test_budget as exact_buffers,GRAPH_WORKSPACE
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_baselines import relabel
from probe_graph_selective_participation import budgets
from probe_graph_social_serial_mixed import fixtures as mixed_fixtures,prior_structures

CONTRACT="managed-qualified-continual-graph-v1"
FIRST_PIN="2519f96fceff4d80478531edb2281eaf4f0757a227f8213421c1bc42a4da0d2b"
SECOND_PIN="4a0d64a0ec2e62e7cc44e4dc29369a75e35b8acde4d818cbcea7ff243509dc2e"
CONTINUAL_DATA="3c45aa1e5a6c7c72e512acd589620358f612226ec8ec37702db33e00f03c6df2"
CONTINUAL_PRED="88d1790436562e0c05620ec96e9c16a613dd1eb07748e09fa7fe17d9fea23886"
# Reserve the exact preregistered dev167/168 corpora, without depending on
# those branches' material or eventual scientific outcome.
CONSENT_PLAN=(("practice",8,8),("practice",9,8),("holdout",10,8),("holdout",11,8),
      ("holdout",12,8),("structure_ood",9,8))
CONTEXT_PLAN=(("practice",9,16),("practice",11,16),("holdout",8,8),("holdout",9,8),
      ("holdout",10,8),("holdout",11,8),("holdout",12,8),("structure_ood",9,8))


def require(ok,why):
    if not ok:raise ContractError(why)


@memoized_fixture
def fixtures():
    import random
    seen=prior_structures();mixed,n=mixed_fixtures()
    require(n==len(seen)==4706 and _hash(mixed)==FIRST_PIN,"managed exact dev166 corpus")
    seen.update(s for r in mixed for s in r["structures"])
    consent=draw_rows(seen,CONSENT_PLAN,seed=167101);random.Random(167001).shuffle(consent)
    require(len(seen)==4898 and _hash(consent)==SECOND_PIN,"managed exact dev167 corpus")
    seen.update(r["structure"] for r in consent)
    context=draw_rows(seen,CONTEXT_PLAN,seed=168101,max_payload=126)
    seen.update(r["structure"] for r in context);require(len(seen)==5154,"managed history boundary")
    cohorts={}
    for phase,seed,n in (("qualification",169101,4),("held",169102,8)):
        plan=(("holdout",8,n),("holdout",10,n),("structure_ood",9,n))
        majority=draw_rows(seen,plan,seed=seed,max_payload=48)
        seen.update(r["structure"] for r in majority)
        second=draw_second(seen,seed=seed,plan=plan,max_payload=48)
        require(all(len(r["payload"])<=48 for r in second),"managed second transport bound")
        seen.update(r["structure"] for r in second)
        cohorts[phase]=[r["payload"] for r in majority+second]
    require(len(cohorts["qualification"])==48 and len(cohorts["held"])==96 and len(seen)==5298,
        "managed independent case counts")
    return cohorts


class Verifier:
    def __init__(self):self.target=();self.calls=0
    def set(self,r):self.target=tuple(r["expected"])
    def __call__(self,v):
        self.calls+=1
        return v==self.target,sum(a==b for a,b in zip(v,self.target))/3.


def episodes(cases):
    out=[]
    for i,p in enumerate(cases):
        for arm,raw in (("original",p),("relabel",list(relabel(p,seed=169102,graph_id=_hash(p))))):
            y=expected(raw)
            for j,t in enumerate(TASK_TAGS):
                pos=(i+j)%3;parts=[[99],[99],[99]];parts[pos]=list(graph_part(raw,task=t));target=[0.]*3;target[pos]=y[t]
                out.append({"episode":f"{i}-{arm}-{t}","parts":parts,"expected":target,"task":t,"arm":arm})
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--continual",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);source=a.continual.resolve();torch.set_num_threads(2)
    require(not (source/"parents").exists() and not (source/"teacher").exists(),"managed teacher/parent absence")
    prior=json.loads((source/"report.json").read_text());staged=json.loads((source/"stage.json").read_text())
    require(prior["two_cycle_pass"] and prior["dataset_sha256"]==CONTINUAL_DATA and prior["prediction_sha256"]==CONTINUAL_PRED,
        "managed exact dev165 result reproduction")
    import shutil
    names={m:f"165101-{m}-159001" for m in ("trained","initial","shuffled")}
    for name in names.values():shutil.copytree(source/name,root/name)
    cases=fixtures();_write(root/"fixtures.json",cases)
    rows=episodes(cases["held"]);_write(root/"episodes.json",rows)
    db=Cooperation(root/"population.sqlite");v=Verifier();proofs={};records=[]
    try:
        cores={m:GraphNativeCore(root/name,expected_sha256=staged["pins"][name],count=3) for m,name in names.items()}
        good=cores["trained"];session="continual";first=rows[0];payload=pack_ports(first["parts"]);v.set(first)
        def population(c):
            return SocialPopulation(db,[c],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1",
                impulse_source_sha256=_hash(["managed-continual-constant-v1"]))
        pop=population(good)
        # Missing qualification must fail before native work or genesis.
        before=v.calls
        try:pop.run(session,"missing-proof",[1.],payload,v,oracle_id="continual",all_active=True,learn=False,recall=False)
        except ContractError as e:require("qualification" in str(e),"unexpected missing proof error")
        else:raise ContractError("unqualified admission")
        require(v.calls==before and good.resident_weight_bytes()==0 and
            db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(session,)).fetchone() is None,"missing qualification rollback")
        for mode,c in cores.items():
            c.assert_live();proofs[mode]=qualify(db,session,c,cases["qualification"])
            require(proofs[mode]["record"]["qualified"]==(mode=="trained"),"managed qualification controls")
            c.release_weights()
            if mode!="trained":
                try:population(c).run(session,"rejected-"+mode,[1.],payload,v,oracle_id="continual",all_active=True,learn=False,recall=False)
                except ContractError as e:require("qualification" in str(e),"unexpected rejected proof error")
                else:raise ContractError("control admission")
                require(c.resident_weight_bytes()==0 and v.calls==before,"negative qualification no inference")
        cap=good.required_weight_bytes;require(cap==WEIGHT_BYTES==99244,"managed complete learned material")
        # Existing work/buffer guards require a bound population. Bind
        # only after the actual qualification, with an explicit weight cap
        # and no episode, oracle invocation or native forward.
        try:bind_qualified_population(pop,session,weight_budget_bytes=cap-1)
        except ContractError as e:require("weight budget" in str(e),"unexpected genesis cap refusal")
        else:raise ContractError("managed genesis cap refusal")
        require(good.resident_weight_bytes()==0 and v.calls==before and
            db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(session,)).fetchone() is None,
            "managed genesis cap no allocation/history")
        bound=bind_qualified_population(pop,session,weight_budget_bytes=cap)
        require(bound==_hash(pop.spec) and v.calls==before and
            db.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=?",(session,)).fetchone() is None,
            "managed explicit no-episode genesis")
        wb,bb=budgets(pop,rows)
        genesis=pop.run(session,"genesis",[1.],payload,v,oracle_id="continual",all_active=True,learn=False,recall=False,
            native_work_budget=wb,native_buffer_budget=bb)
        require(genesis["verified"] and genesis["released"]==first["expected"],"managed qualified genesis")
        good.release_weights();before=v.calls
        try:prepare_native_resources(pop,session,budgets={"cpu":cap-1})
        except ContractError:pass
        else:raise ContractError("managed weight cap refusal")
        require(good.resident_weight_bytes()==0 and v.calls==before,"managed cap refusal before allocation")
        app=NativeApplication(pop,session,oracle=v,oracle_id="continual",weight_budgets={"cpu":cap},work_budget=wb,
            buffer_budget=bb,diagnostic_all_active=True)
        app.prepare()
        before_source=_source(pop,session);before=v.calls
        for kind,budget in (("work",exact_test_budget(pop,payload,[good.id])),("buffer",exact_buffers(pop,payload,[good.id]))):
            if kind=="work":budget["native"][good.material_sha256]["dense_macs"]-=1
            else:budget["devices"]["cpu"][GRAPH_WORKSPACE]-=1
            try:pop.run(session,"bad-"+kind,[1.],payload,v,oracle_id="continual",all_active=True,learn=False,recall=False,
                **({"native_work_budget":budget} if kind=="work" else {"native_buffer_budget":budget}))
            except ContractError:pass
            else:raise ContractError("managed logical cap refusal "+kind)
            require(_source(pop,session)==before_source and v.calls==before,"managed cap rollback "+kind)
        counts={t:{"original":0,"relabel":0} for t in TASK_TAGS}
        for row in rows:
            v.set(row);res=app.run(row["episode"],[1.],row["parts"],recall=False)
            ok=res["verified"] and res["output"]==row["expected"]
            counts[row["task"]][row["arm"]]+=ok;records.append({"episode":row["episode"],"correct":ok,"receipt_sha256":res["receipt_sha256"]})
        require(_source(pop,session)["heads_sha256"]==before_source["heads_sha256"],"managed frozen heads")
        registry=save_registered_checkpoint(app,material_root=root,verifier_sha256="7"*64)
        good.release_weights()
        restored=restore_registered_checkpoint(db,session,registry,material_root=root,oracle=v,oracle_id="continual",verifier_sha256="7"*64)
        require(restored._resource_plan()["devices"]["cpu"]=={"required_bytes":cap,"resident_bytes":0},"managed cold restore")
        restored.prepare();last=rows[-1];v.set(last);before=v.calls
        replay=restored.run(last["episode"],[1.],last["parts"],recall=False)
        require(replay["historical"] and replay["receipt_sha256"]==records[-1]["receipt_sha256"] and v.calls==before,"managed exact historical replay")
        fresh=restored.run("fresh",[1.],last["parts"],recall=False)
        require(fresh["verified"] and fresh["output"]==last["expected"],"managed fresh restart")
        # Corrupt stored qualification, verify registry restore refuses
        # without native load, then restore exact original evidence.
        db.db.execute("UPDATE graph_native_qualifications_v1 SET sha=? WHERE session=? AND artifact=?",
            ("0"*64,session,good.artifact_sha256));db.db.commit()
        try:restore_registered_checkpoint(db,session,registry,material_root=root,oracle=v,oracle_id="continual",verifier_sha256="7"*64)
        except ContractError:pass
        else:raise ContractError("managed corrupt qualification restored")
        db.db.execute("UPDATE graph_native_qualifications_v1 SET sha=? WHERE session=? AND artifact=?",
            (proofs["trained"]["sha256"],session,good.artifact_sha256));db.db.commit()
        report={"status":"COMPLETED","contract":CONTRACT,"prior":5154,"new_graphs":144,"qualification_cases":48,
            "held_graphs":96,"held_native_episodes":576,"dataset_sha256":_hash(cases),"records_sha256":_hash(records),
            "qualification":{m:{"qualified":p["record"]["qualified"],"sha256":p["sha256"],"counts":p["record"]["counts"]}
                for m,p in proofs.items()},"counts":counts,"weight_bytes":cap,"registry":registry,
            "missing_and_negative_refused":True,"weight_work_buffer_refused":True,"frozen_heads":True,
            "cold_registry":True,"historical_replay":True,"fresh_restart":True,"corrupt_qualification_refused":True,
            "managed_pass":all(v["original"]==v["relabel"]==96 for v in counts.values()),
            "scope":"trusted independent host qualification and managed CPU reference application, explicit task tags, no automatic admission or physical VRAM claim"}
        _write(root/"qualification.json",proofs);_write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()


if __name__=="__main__":main()
