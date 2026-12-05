"""Actual local consent learning between competing native receiver peers."""
import argparse
import json
import random
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.fixture_memo import memoized_fixture
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import CONSENT_POLICY,diagnostic_budget
from vibeweights.social_serial_consent import ConsentGraphPeer,ConsentWspPeer
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_social_serial_mixed import fixtures as mixed_fixtures,prior_structures

CONTRACT="social-native-local-consent-v1"
PLAN=(("practice",8,8),("practice",9,8),("holdout",10,8),("holdout",11,8),
      ("holdout",12,8),("structure_ood",9,8))
MIXED_PIN="2519f96fceff4d80478531edb2281eaf4f0757a227f8213421c1bc42a4da0d2b"


def require(ok,why):
    if not ok:raise ContractError(why)


@memoized_fixture
def fixtures():
    seen=prior_structures();old,n=mixed_fixtures()
    require(n==len(seen)==4706 and _hash(old)==MIXED_PIN,"consent dev166 exact corpus")
    seen.update(s for r in old for s in r["structures"])
    require(len(seen)==4898,"consent history exclusion")
    rows=draw_rows(seen,PLAN,seed=167101)
    audit_rows(rows,seen,PLAN)
    rng=random.Random(167001);rng.shuffle(rows)
    require(len(rows)==96,"consent fresh graph count")
    return rows,len(seen)


class Verifier:
    def __init__(self):self.target=0.;self.calls=0
    def set(self,r):self.target=float(2*(r["reachable_count"]%2)-1)
    def __call__(self,v):
        self.calls+=1;return v==(self.target,),1. if v==(self.target,) else (0. if v==(0.,) else -1.)


def attempt(receipt,group):
    matches=[r for r in receipt["serial_causal"]["attempts"] if r["members"]==sorted(group)]
    require(len(matches)==1,"consent actual subset cardinality");return matches[0]


def inspect(receipt,good,bad,n):
    full=attempt(receipt,["g",good,bad])
    g=attempt(receipt,["g",good]);b=attempt(receipt,["g",bad])
    choices=[d for d in full["consent"] if d["owner"]=="g"]
    require(len(choices)==1 and len(choices[0]["candidates"])==2 and choices[0]["chosen"] is not None,
        "consent full actual compatible offers")
    choice=choices[0]["chosen"]["peer"]
    pair_ok=g["assessment"]["verified"] and b["assessment"]["verified"]==(n%2==0)
    return {"verified":receipt["verified"],"chosen":choice,"preferred":choice==good,
        "pair_control_exact":pair_ok,"good_pair":g["assessment"]["verified"],"other_pair":b["assessment"]["verified"],
        "credit":receipt["serial_causal"]["partner_credit"].get("g",{}),
        "full_marginal_credit":receipt["serial_causal"]["participation_credit"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    train=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
    require(len(train)==32 and len(held)==64 and sum(r["size"]%2 for r in train)==16 and
        sum(r["size"]%2 for r in held)==32,"consent even odd allocation")
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3);g.assert_live()
    wa=LoopedParityCore(a.wsp_source,device="cpu");wb=LoopedParityCore(a.wsp_source,device="cpu")
    ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
    paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa)
    swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        # Counterbalance lexical tie break; neither the producer nor the
        # social selection head receives these semantic assignments.
        for order,good,bad in (("good-first","a","z"),("bad-first","z","a")):
            cores=[ConsentGraphPeer("g",g),ConsentWspPeer(good,wa,paired),ConsentWspPeer(bad,wb,swapped)]
            pop=SocialPopulation(db,cores,width=1,credit_policy=CONSENT_POLICY,impulse_source_sha256=_hash(["consent-constant-v1"]))
            for mode in ("trained","untrained"):
                session=f"{order}-{mode}"
                def run(r,ep,*,learn=False,cap=None):
                    v.set(r);payload=r["payload"]
                    return pop.run(session,ep,[1.],payload,v,oracle_id="consent",all_active=True,recall=False,
                        learn=learn,serial_budget=diagnostic_budget(pop,payload,["g","a","z"]) if cap is None else cap)
                cap=diagnostic_budget(pop,train[0]["payload"],["g","a","z"]);cap["native_forwards"]-=1
                before=v.calls
                try:run(train[0],"bad-budget",cap=cap)
                except ContractError as e:require("aggregate budget" in str(e),"consent cap error")
                else:raise ContractError("consent budget exceeded accepted")
                require(v.calls==before and not db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(session,)).fetchone(),
                    "consent cap rollback")
                practices=[]
                if mode=="trained":
                    for i,r in enumerate(train):
                        rec=run(r,f"practice-{i}",learn=True)
                        m=inspect(rec,good,bad,r["size"]);practices.append(m)
                        records.append({"session":session,"phase":"practice","case":_hash(r),"metrics":m,"receipt":rec})
                heads=list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))
                summary={"even":{"cases":0,"verified":0,"preferred":0,"pair_control_exact":0},
                    "odd":{"cases":0,"verified":0,"preferred":0,"pair_control_exact":0}}
                for i,r in enumerate(held):
                    rec=run(r,f"held-{i}")
                    m=inspect(rec,good,bad,r["size"])
                    b=summary["odd" if r["size"]%2 else "even"];b["cases"]+=1
                    for k in ("verified","preferred","pair_control_exact"):b[k]+=m[k]
                    records.append({"session":session,"phase":"held","case":_hash(r),"metrics":m,"receipt":rec})
                require(heads==list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,))),
                    "consent frozen heads")
                before=v.calls;old=records[-1]["receipt"];again=run(held[-1],f"held-{len(held)-1}")
                require(again["historical"] and v.calls==before and {k:v for k,v in again.items() if k!="historical"}==
                    {k:v for k,v in old.items() if k!="historical"},"consent historical replay")
                results[session]={"held":summary,"practice_pair_controls":all(m["pair_control_exact"] for m in practices),
                    "practice_pair_credit":all(m["credit"]=={good:1.,bad:(1. if m["other_pair"] else -1.)} for m in practices),
                    "frozen_heads":True,"budget_rollback":True,"historical_replay":True}
            t=results[f"{order}-trained"];u=results[f"{order}-untrained"]
            gates[order]={"exact_held":all(v["verified"]==v["cases"]==32 for v in t["held"].values()),
                "pair_controls":all(v["pair_control_exact"]==32 for arm in (t,u) for v in arm["held"].values())
                    and t["practice_pair_controls"],"pair_credit":t["practice_pair_credit"],
                "preferred_on_odd":t["held"]["odd"]["preferred"]==32,
                "no_degradation":sum(v["verified"] for v in t["held"].values())>=sum(v["verified"] for v in u["held"].values())}
        gates["counterbalanced_improvement"]={"strict_total":sum(v["verified"] for key,r in results.items() if key.endswith("-trained") and not key.endswith("-untrained") for v in r["held"].values())>
            sum(v["verified"] for key,r in results.items() if key.endswith("-untrained") for v in r["held"].values())}
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":96,"practice":32,"held":64,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"results":results,"gates":gates,
        "consent_pass":all(all(v.values()) for v in gates.values()),
        "scope":"two compatible actual receivers, deliberately swapped bridge control, constant impulse and forced participation, learned local producer consent only"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
