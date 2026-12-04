"""Independent qualified growth of a previously learned native population."""
import argparse
import json
import random
import shutil
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.graph_native_qualification import qualify,extend_qualified_population,expected
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports,unpack_ports
from vibeweights.native_application import NativeApplication
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.social_revisions import history
from vibeweights.social_selection import _source
from vibeweights.majority_curriculum import draw_rows
from vibeweights.continual_graph_experiment import draw_second
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_social_serial_discovery import fixtures as discovery_fixtures,prior_exclusions
from probe_graph_selective_participation import budgets
from probe_graph_wsp_cooperation import TRANSPORT

CONTRACT="qualified-native-additive-growth-v1"
DISCOVERY_PIN="c5a4c7fd6a85b73d6c1fc1bc9eb29395dbd2580e660749eb4e510ba8560c5c98"
CONTINUAL_DATA="3c45aa1e5a6c7c72e512acd589620358f612226ec8ec37702db33e00f03c6df2"
CONTINUAL_PRED="88d1790436562e0c05620ec96e9c16a613dd1eb07748e09fa7fe17d9fea23886"
TASKS=("reachability","majority","second")
WIDTH=64


def require(ok,why):
    if not ok:raise ContractError(why)


def reserve(seen):
    # Reconstruct only the preregistered structural sets of the parallel
    # candidates dev171-173, independent of their outputs. Ordering of
    # contexts and unsupported numeric cases does not change graph sets.
    held=(("holdout",8,8),("holdout",9,8),("holdout",10,8),("holdout",11,8),
          ("holdout",12,8),("structure_ood",9,8))
    practice=(("practice",9,24),("practice",11,24))
    for seed,plan in ((171101,practice),(171102,practice),(171103,held),
        (172101,(("practice",9,8),("practice",11,8))),(172102,practice),(172103,held),
        (173101,practice),(173102,practice),(173103,held)):
        rows=draw_rows(seen,plan,seed=seed,max_payload=126)
        seen.update(r["structure"] for r in rows)
    require(len(seen)==6290,"growth reserved history")


def impulse(payload):
    # One supplied primary transport port. Generic transform of its first
    # numeric symbol; no owner ID, target, oracle or task-to-owner mapping.
    x=[0.]*WIDTH
    tag=unpack_ports(payload,3)[0][0]
    x[int(_hash(["leading-symbol-v1",tag])[:8],16)%WIDTH]=1.
    return x


def fixtures(*,return_seen=False):
    with fixture_cache():
        seen=prior_exclusions();old,n=discovery_fixtures()
        require(n==len(seen)==5298 and _hash(old)==DISCOVERY_PIN,"growth exact dev170 corpus")
        seen.update(r["graph"]["structure"] for r in old if r["graph"] is not None)
    require(len(seen)==5490,"growth dev170 boundary");reserve(seen)
    plan=(("holdout",8,4),("holdout",10,4),("structure_ood",9,4))
    a=draw_rows(seen,plan,seed=174101,max_payload=48);seen.update(r["structure"] for r in a)
    b=draw_second(seen,seed=174101,plan=plan,max_payload=48);seen.update(r["structure"] for r in b)
    qualification=[r["payload"] for r in a+b];require(len(qualification)==48,"growth qualification")
    rng=random.Random(174001);bits_seen=set()
    def parity(lead):
        while True:
            p=[lead,*[rng.randrange(2) for _ in range(rng.randrange(7,12))]]
            if tuple(p) not in bits_seen:bits_seen.add(tuple(p));return p
    def parity_rows(n):
        return [{"family":"parity","parts":[p,[99],[99]],"expected":[float(2*(sum(p)%2)-1),0.,0.]}
                for lead in (0,1) for p in (parity(lead) for _ in range(n))]
    initial=parity_rows(16);rng.shuffle(initial)
    held_old=parity_rows(8);rng.shuffle(held_old)
    out={"qualification":qualification,"initial":initial,"old_held":held_old}
    for phase,num,seed in (("practice",8,174102),("held",12,174103)):
        rows=[]
        for j,t in enumerate(TASKS):
            plan=(("holdout",8,num//2),("structure_ood",9,num-num//2))
            if t=="second":graphs=draw_second(seen,seed=seed+j,plan=plan,max_payload=48)
            else:graphs=draw_rows(seen,plan,seed=seed+j,max_payload=48)
            seen.update(r["structure"] for r in graphs)
            for r in graphs:
                p=r["payload"];rows.append({"family":t,"parts":[list(graph_part(p,task=t)),[99],[99]],
                    "expected":[expected(p)[t],0.,0.],"structure":r["structure"]})
        rows.extend(parity_rows(8))
        rows.extend({"family":"unsupported","parts":[[99,174000+i+(16 if phase=="held" else 0)],[99],[99]],
            "expected":[0.,0.,0.]} for i in range(16))
        rng.shuffle(rows);out[phase]=rows
    require(len(seen)==6458 and len(out["practice"])==80 and len(out["held"])==104,"growth exact fresh allocation")
    require(len({tuple(impulse(pack_ports([[t],[99],[99]]))) for t in (0,1,13,23,24,99)})==6,
        "growth generic impulse collision")
    return (out,frozenset(seen)) if return_seen else out


class Verifier:
    def __init__(self):self.target=();self.calls=0
    def set(self,r):self.target=tuple(r["expected"])
    def __call__(self,v):
        self.calls+=1
        good=sum(x==y and y!=0 for x,y in zip(v,self.target))
        wrong=sum(x!=0 and x!=y for x,y in zip(v,self.target))
        return any(self.target) and v==self.target,(good-wrong)/3.


def refuse(fn,fragment):
    try:fn()
    except ContractError as e:require(fragment in str(e),"unexpected refusal "+str(e))
    else:raise ContractError("growth missing refusal "+fragment)


def receipt(db,session,ep):
    raw,sha=db.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,ep)).fetchone()
    r=json.loads(raw);require(_hash(r)==sha,"growth receipt pin");return r,sha


def head_rows(db,session):
    return list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--continual",type=Path,required=True);parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);source=a.continual.resolve();torch.set_num_threads(2)
    require(not (source/"parents").exists() and not (source/"teacher").exists(),"growth teacher/parent absence")
    prior=json.loads((source/"report.json").read_text());staged=json.loads((source/"stage.json").read_text())
    require(prior["two_cycle_pass"] and prior["dataset_sha256"]==CONTINUAL_DATA and prior["prediction_sha256"]==CONTINUAL_PRED,
        "growth exact dev165 result reproduction")
    names={m:f"165101-{m}-159001" for m in ("trained","initial")}
    for name in names.values():shutil.copytree(source/name,root/name)
    wsp=root/"wsp"
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        dest=wsp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.wsp_source/name,dest)
    data=fixtures();_write(root/"fixtures.json",data)
    db=Cooperation(root/"population.sqlite");v=Verifier();records=[];session="growth"
    try:
        w=LoopedPortCore("w",LoopedParityCore(wsp,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
        good=GraphNativeCore(root/names["trained"],expected_sha256=staged["pins"][names["trained"]],count=3)
        bad=GraphNativeCore(root/names["initial"],expected_sha256=staged["pins"][names["initial"]],count=3)
        def population(cores):
            return SocialPopulation(db,cores,width=WIDTH,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1",
                impulse_source_sha256=_hash(["growth-leading-symbol-v1",WIDTH]))
        pop=population([w]);future=population([w,good]);rows=data["initial"]+data["old_held"]+data["practice"]+data["held"]
        # Use the same host work/buffer limits before and after revision,
        # so the application can replay an old exact episode spec.
        wb,bb=budgets(future,rows)
        oldcap=w._kernel.required_weight_bytes;cap=oldcap+good.required_weight_bytes
        first=data["initial"][0];p=pack_ports(first["parts"]);v.set(first)
        initial=pop.run(session,"genesis",impulse(p),p,v,oracle_id="growth",learn=False,recall=False,all_active=True)
        require(initial["verified"],"growth old native genesis")
        oldapp=NativeApplication(pop,session,oracle=v,oracle_id="growth",weight_budgets={"cpu":oldcap},work_budget=wb,buffer_budget=bb)
        oldapp.prepare()
        def run_learning(handle,ep,row):
            p=pack_ports(row["parts"]);v.set(row)
            return handle.run(session,ep,impulse(p),p,v,oracle_id="growth",learn=True,recall=False,empty_shots=1,
                seed=int(_hash(["growth-episode-v1",ep])[:16],16)%2**63,native_work_budget=wb,native_buffer_budget=bb)
        for i,row in enumerate(data["initial"]):
            run_learning(pop,f"initial-{i}",row)
        old_results=[]
        for i,row in enumerate(data["old_held"]):
            v.set(row);ep=f"old-{i}";res=oldapp.run(ep,impulse(pack_ports(row["parts"])),row["parts"],recall=False)
            old_results.append(res);require(res["verified"] and res["output"]==row["expected"],"growth old learned competence")
        source_pin=_source(pop,session);h0=head_rows(db,session);before=v.calls;genesis_sha=_hash(pop.spec)
        def extend(c,limit=cap):
            return extend_qualified_population(pop,session,c,expected_sha256=genesis_sha,weight_budget_bytes=limit)
        refuse(lambda:extend(good),"qualification required")
        require(good.resident_weight_bytes()==0 and _source(pop,session)==source_pin and v.calls==before,"growth missing proof rollback")
        # Qualification uses separate trusted host evaluation, with exact
        # combined owned material cap. Release candidate after each test.
        bad.assert_live();badproof=qualify(db,session,bad,data["qualification"]);bad.release_weights()
        require(not badproof["record"]["qualified"],"growth negative qualification")
        refuse(lambda:extend(bad),"qualification")
        good.assert_live();proof=qualify(db,session,good,data["qualification"]);good.release_weights()
        require(proof["record"]["qualified"],"growth trained qualification")
        refuse(lambda:extend(good,cap-1),"weight budget exceeded")
        require(good.resident_weight_bytes()==bad.resident_weight_bytes()==0 and _source(pop,session)==source_pin
            and head_rows(db,session)==h0 and v.calls==before,"growth failed admission no history/allocation")
        grown=extend(good);chain=history(db.db,session)
        require(len(chain)==2 and chain[0]==(pop.spec,genesis_sha) and chain[1]==(grown.spec,_hash(grown.spec))
            and head_rows(db,session)==h0 and v.calls==before,"growth exact additive revision")
        require(grown._head(session,good.id,"")[1:]==(0,"") and all(grown._head(session,a,b)[1:]==(0,"")
            for a,b in (("w",good.id),(good.id,"w"))),"growth zero candidate experience")
        refuse(lambda:oldapp.run("stale",[1.]*WIDTH,first["parts"],recall=False),"stale population")
        app=NativeApplication(grown,session,oracle=v,oracle_id="growth",weight_budgets={"cpu":cap},work_budget=wb,buffer_budget=bb)
        app.prepare()
        old=data["old_held"][0];v.set(old);before=v.calls
        replay=app.run("old-0",impulse(pack_ports(old["parts"])),old["parts"],recall=False)
        require(replay["historical"] and replay["receipt_sha256"]==old_results[0]["receipt_sha256"] and v.calls==before,
            "growth historical old revision replay")
        for i,row in enumerate(data["practice"]):
            rr=run_learning(grown,f"practice-{i}",row)
            records.append({"phase":"practice","family":row["family"],"receipt_sha256":receipt(db,session,f"practice-{i}")[1]})
        frozen=_source(grown,session)["heads_sha256"];counts={}
        for i,row in enumerate(data["held"]):
            ep=f"held-{i}";v.set(row);p=pack_ports(row["parts"])
            res=app.run(ep,impulse(p),row["parts"],recall=False);rr,sha=receipt(db,session,ep)
            wanted=[] if row["family"]=="unsupported" else ["w"] if row["family"]=="parity" else [good.id]
            correct=res["output"]==(None if not wanted else row["expected"]) and res["verified"]==bool(wanted)
            s=counts.setdefault(row["family"],{"cases":0,"correct":0,"exact_members":0,"joint":0,"core_calls":0})
            s["cases"]+=1;s["correct"]+=correct;s["exact_members"]+=rr["members"]==wanted
            s["joint"]+=correct and rr["members"]==wanted;s["core_calls"]+=rr["core_calls"]
            require(not rr["updates"] and not rr["shot_ids"],"growth frozen held")
            records.append({"phase":"held","family":row["family"],"receipt_sha256":sha})
        require(_source(grown,session)["heads_sha256"]==frozen,"growth frozen heads")
        registry=save_registered_checkpoint(app,material_root=root,verifier_sha256="7"*64)
        w._kernel.release_weights();good.release_weights()
        restored=restore_registered_checkpoint(db,session,registry,material_root=root,oracle=v,oracle_id="growth",verifier_sha256="7"*64)
        restored.prepare();v.set(old);before=v.calls
        replay=restored.run("old-0",impulse(pack_ports(old["parts"])),old["parts"],recall=False)
        require(replay["historical"] and replay["receipt_sha256"]==old_results[0]["receipt_sha256"] and v.calls==before,
            "growth restored old history")
        last=data["held"][-1];v.set(last)
        fresh=restored.run("fresh",impulse(pack_ports(last["parts"])),last["parts"],recall=False)
        expected_fresh=None if last["family"]=="unsupported" else last["expected"]
        fresh_ok=fresh["output"]==expected_fresh and fresh["verified"]==(expected_fresh is not None)
        report={"status":"COMPLETED","contract":CONTRACT,"prior":6290,"new_graphs":168,"qualification":48,
            "practice":80,"held":104,"old_held":16,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
            "old_weight_bytes":oldcap,"grown_weight_bytes":cap,"counts":counts,"revision_count":2,"registry":registry,
            "qualified":proof["sha256"],"negative_qualification_refused":True,"missing_qualification_refused":True,
            "weight_cap_refused":True,"history_preserved":True,"new_heads_zero":True,"stale_handle_refused":True,
            "historical_old_revision_replay":True,"restored_old_revision_replay":True,"fresh_restart":fresh_ok,
            "growth_pass":fresh_ok and all(s["joint"]==s["cases"] for s in counts.values()),
            "scope":"trusted qualified additive admission, supplied primary-port numeric contexts, old WSP and new graph material, no autonomous candidate creation/selection or physical VRAM claim"}
        _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()


if __name__=="__main__":main()
