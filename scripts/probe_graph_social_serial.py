"""Fresh native serial causal execution through SocialPopulation.run."""
import argparse
import json
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import GraphStatePeer,WspStatePeer,POLICY,diagnostic_budget
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_weights import stage as direct_stage
from vibeweights.reachability_learned_gates import stage as trained_stage,teacher_examples
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from vibeweights.majority_curriculum import draw_rows
from probe_graph_serial_peers import fixtures as previous
from probe_graph_acquired_competence import fixtures as acquired,historical_structures

CONTRACT="social-native-serial-causal-v1"
PLAN=(("holdout",8,4),("holdout",10,8),("structure_ood",9,4))


def require(ok,why):
    if not ok:raise ContractError(why)


def fixtures():
    with fixture_cache():
        seen=set(historical_structures())
        old,prior=acquired();require(len(seen)==prior==3114,"historical count")
        old_set={r["structure"] for r in old};seen.update(old_set)
        serial,prior=acquired(seed=160101,exclude_structures=old_set,pairs_per_split=8,packed=True)
        require(prior==3306 and len(serial)==64,"serial prior")
        seen.update(r["structure"] for r in serial)
        earlier=draw_rows(seen);seen.update(r["structure"] for r in earlier)
        peer,prior=previous();require(prior==len(seen)==3594,"peer prior")
        seen.update(r["structure"] for r in peer)
    require(len(seen)==3618,"social serial prior")
    rows=draw_rows(seen,PLAN,seed=163101)
    require(len(rows)==32,"social serial fixtures")
    return rows,len(seen)


class Verifier:
    def __init__(self):self.calls=0;self.expected=None
    def set(self,row):self.expected=float(2*(row["reachable_count"]%2)-1)
    def __call__(self,value):
        self.calls+=1
        ok=value==(self.expected,)
        return ok,float(ok)


def counts(db):
    return tuple(db.db.execute("SELECT COUNT(*) FROM "+t).fetchone()[0] for t in
        ("social_episodes_v1","social_heads_v1","serial_workspace_receipts_v1","social_population_v1"))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    db=Cooperation(root/"social.sqlite");records=[];results={}
    try:
        for mode in ("direct","trained"):
            directory=root/mode;directory.mkdir()
            gpin=direct_stage(directory/"graph",id="g") if mode=="direct" else trained_stage(
                directory/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
            core=GraphNativeCore(directory/"graph",expected_sha256=gpin,count=3);core.assert_live()
            kernel=LoopedParityCore(a.wsp_source,device="cpu")
            bp=bridge_stage(directory/"bridge",kernel,"paired")
            peers=[GraphStatePeer("g",core),WspStatePeer("w",kernel,Stitch(directory/"bridge",expected_sha256=bp,receiver=kernel))]
            pop=SocialPopulation(db,peers,width=1,credit_policy=POLICY);v=Verifier()
            def run(row,ep,*,learn=False,all_active=False,oracle=v,serial_budget=None):
                v.set(row)
                cap=diagnostic_budget(pop,row["payload"],["g","w"]) if serial_budget is None else serial_budget
                return pop.run(mode,ep,[1.],row["payload"],oracle,oracle_id="serial",learn=learn,
                    all_active=all_active,recall=True,serial_budget=cap)
            before=counts(db);n=v.calls;cap=diagnostic_budget(pop,rows[0]["payload"],["g","w"]);cap["native_forwards"]-=1
            try:run(rows[0],"bad-budget",all_active=True,serial_budget=cap)
            except ContractError as e:require("aggregate budget" in str(e),"unexpected budget refusal")
            else:raise ContractError("serial aggregate cap-1 accepted")
            require(counts(db)==before and v.calls==n,"budget rollback")
            # Fail after one workspace receipt has been written; the entire social transaction must roll back.
            calls=[]
            def bad_oracle(value):
                calls.append(value)
                if len(calls)==2:raise RuntimeError("deliberate verifier failure")
                return v(value)
            try:run(rows[0],"bad-oracle",all_active=True,oracle=bad_oracle)
            except RuntimeError as e:require(str(e)=="deliberate verifier failure","unexpected oracle failure")
            else:raise ContractError("serial failing oracle accepted")
            require(len(calls)==2 and counts(db)==before,"serial transactional rollback")
            for i,row in enumerate(rows[:8]):
                rec=run(row,f"practice-{i}",learn=True,all_active=True)
                require(rec["verified"] and rec["serial_causal"]["participation_credit"]=={"g":1.,"w":1.}
                    and rec["serial_causal"]["independent_competence"]=={"g":False,"w":False},"serial practice causal credit")
            heads=[list(x) for x in db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(mode,))]
            outcome=[]
            for i,row in enumerate(rows[8:]):
                rec=run(row,f"held-{i}")
                sc=rec["serial_causal"]
                correct=rec["verified"] and rec["released"]==[v.expected]
                joint=bool(correct and rec["members"]==["g","w"] and sc["participation_credit"]=={"g":1.,"w":1.}
                    and sc["independent_competence"]=={"g":False,"w":False})
                if rec["members"]==["g","w"]:
                    require(sc["actual"]["native_forwards"]==4 and sc["actual"]["subsets"]==4 and rec["oracle_calls"]==4,
                        "serial actual intervention costs")
                records.append(rec);outcome.append((bool(correct),joint))
            require(heads==[list(x) for x in db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(mode,))],"serial frozen heads")
            last=records[-1];n=v.calls;before=counts(db)
            core.release_weights();kernel.release_weights()
            replay=run(rows[-1],"held-23")
            require(replay["historical"] and {k:v for k,v in replay.items() if k!="historical"}==
                {k:v for k,v in last.items() if k!="historical"} and v.calls==n and counts(db)==before
                and core.resident_weight_bytes()==kernel.parameter_bytes()==0,"serial cold historical replay")
            results[mode]={"verified":sum(a for a,b in outcome),"joint":sum(b for a,b in outcome),
                "held":len(outcome),"budget_rollback":True,"oracle_rollback":True,"cold_replay":True,
                "frozen_heads":True,"native_forwards":sum(r["serial_causal"]["actual"]["native_forwards"] for r in records if r["session"]==mode)}
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":len(rows),"practice":8,"held":24,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"results":results,
        "serial_social_pass":all(v["verified"]==v["joint"]==24 for v in results.values()),
        "scope":"two-peer single-port stateless native reference, existing local heads, fixed protocol; no general routing, registry, managed native application or hardware acceptance"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
