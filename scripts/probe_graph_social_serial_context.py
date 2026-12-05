"""Natural contextual coalition activation plus independently learned consent."""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.fixture_memo import memoized_fixture
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import CONTEXT_POLICY,diagnostic_budget
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer,impulse
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_social_serial_mixed import fixtures as mixed_fixtures,prior_structures
from probe_graph_social_serial_consent import fixtures as consent_fixtures,attempt

CONTRACT="social-contextual-native-cooperation-v1"
PLAN=(("practice",9,16),("practice",11,16),("holdout",8,8),("holdout",9,8),
      ("holdout",10,8),("holdout",11,8),("holdout",12,8),("structure_ood",9,8))
CONSENT_PIN="4a0d64a0ec2e62e7cc44e4dc29369a75e35b8acde4d818cbcea7ff243509dc2e"
MIXED_PIN="2519f96fceff4d80478531edb2281eaf4f0757a227f8213421c1bc42a4da0d2b"


def require(ok,why):
    if not ok:raise ContractError(why)


@memoized_fixture
def fixtures():
    seen=prior_structures();mixed,n=mixed_fixtures()
    require(n==len(seen)==4706 and _hash(mixed)==MIXED_PIN,"context exact mixed corpus")
    seen.update(s for r in mixed for s in r["structures"])
    consent,n=consent_fixtures()
    require(n==len(seen)==4898 and _hash(consent)==CONSENT_PIN,"context exact consent corpus")
    seen.update(r["structure"] for r in consent);require(len(seen)==4994,"context exclusion count")
    rows=draw_rows(seen,PLAN,seed=168101,max_payload=126);audit_rows(rows,seen,PLAN)
    groups=defaultdict(list)
    for r in rows:groups[(r["split"],r["size"],r["pair_id"])].append(r)
    counts=defaultdict(int);out=[]
    for (sp,n,pair),rs in groups.items():
        require(len(rs)==2,"context matched pair")
        tag=21+counts[(sp,n)]%2;counts[(sp,n)]+=1
        for r in rs:
            k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
            out.append({"phase":"practice" if sp=="practice" else "held","family":"reachable" if tag==21 else "unreachable",
                "size":n,"graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
    for phase in ("practice","held"):
        for i in range(16):
            out.append({"phase":phase,"family":"unsupported","size":0,"graph":None,
                "payload":[98,i+(0 if phase=="practice" else 16)],"expected":None})
    rng=random.Random(168001);rng.shuffle(out)
    require(len(rows)==160 and len(out)==192,"context exact fixtures")
    for phase,want in (("practice",32),("held",48)):
        for f in ("reachable","unreachable"):
            cohort=[r for r in out if r["phase"]==phase and r["family"]==f]
            require(len(cohort)==want and sum(r["size"]%2 for r in cohort)==(32 if phase=="practice" else 24),
                "context balanced odd and even")
    return out,len(seen)


class Verifier:
    def __init__(self):self.target=None;self.calls=0
    def set(self,r):self.target=r["expected"]
    def __call__(self,v):
        self.calls+=1
        if self.target is None:return False,0. if v==(0.,) else -1.
        ok=v==(self.target,)
        return ok,1. if ok else 0. if v==(0.,) else -1.


def metrics(rec,row,paired,swapped):
    wanted=paired if row["family"]=="reachable" else swapped
    unsupported=row["expected"] is None
    target=None if unsupported else [row["expected"]]
    chosen=None
    full=attempt(rec,rec["members"])
    if full["consent"] and full["consent"][0]["chosen"] is not None:chosen=full["consent"][0]["chosen"]["peer"]
    return {"correct":rec["released"]==target and rec["verified"]==not_unsupported(unsupported),
        "exact_membership":rec["members"]==([] if unsupported else sorted(["g",wanted])),
        "preferred":chosen==(None if unsupported else wanted),
        "native_forwards":rec["serial_causal"]["actual"]["native_forwards"],
        "owner_steps":rec["serial_causal"]["actual"]["owner_steps"]}


def not_unsupported(value):return not value


def check_forced(rec,row,paired,swapped):
    m=metrics(rec,row,paired,swapped)
    wanted=paired if row["family"]=="reachable" else swapped
    other=swapped if wanted==paired else paired
    if row["expected"] is None:
        require(m["correct"] and not rec["serial_causal"]["partner_credit"] and
            rec["serial_causal"]["activation_credit"]=={"a":0.,"g":0.,"z":0.},"context unsupported evidence")
    else:
        pair=attempt(rec,["g",wanted]);alt=attempt(rec,["g",other])
        require(pair["assessment"]["verified"] and alt["assessment"]["verified"]==(row["size"]%2==0),
            "context actual pair control")
        reward={wanted:1.,other:1. if row["size"]%2==0 else -1.}
        require(rec["serial_causal"]["partner_credit"]=={"g":reward} and
            rec["serial_causal"]["activation_credit"]=={"g":1.,**reward},"context separate pair activation evidence")
    return m


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    train=[r for r in rows if r["phase"]=="practice"];held=[r for r in rows if r["phase"]=="held"]
    require(len(train)==80 and len(held)==112,"context phase count")
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3);g.assert_live()
    wa=LoopedParityCore(a.wsp_source,device="cpu");wb=LoopedParityCore(a.wsp_source,device="cpu")
    ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
    paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa);swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        for order,p,q in (("paired-first","a","z"),("swapped-first","z","a")):
            cores=[ContextGraphPeer("g",g),ContextWspPeer(p,wa,paired),ContextWspPeer(q,wb,swapped)]
            for mode in ("histogram","constant"):
                session=f"{order}-{mode}"
                pop=SocialPopulation(db,cores,width=32 if mode=="histogram" else 1,credit_policy=CONTEXT_POLICY,
                    impulse_source_sha256=_hash(["context-impulse-v1",mode]))
                def run(row,ep,*,learn=False,force=False,cap=None):
                    v.set(row);payload=row["payload"]
                    return pop.run(session,ep,impulse(payload,mode),payload,v,oracle_id="context",
                        all_active=force,recall=not force,learn=learn,
                        serial_budget=diagnostic_budget(pop,payload,["g","a","z"]) if cap is None else cap)
                first=next(r for r in train if r["expected"] is not None)
                cap=diagnostic_budget(pop,first["payload"],["g","a","z"]);cap["native_forwards"]-=1
                before=v.calls
                try:run(first,"bad-budget",force=True,cap=cap)
                except ContractError as e:require("aggregate budget" in str(e),"context budget error")
                else:raise ContractError("context cap accepted")
                require(v.calls==before and not db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(session,)).fetchone(),
                    "context budget rollback")
                for i,row in enumerate(train):
                    rec=run(row,f"practice-{i}",learn=True,force=True)
                    check_forced(rec,row,p,q)
                heads=list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))
                summary={}
                for i,row in enumerate(held):
                    natural=run(row,f"held-{i}");forced=run(row,f"held-{i}-forced",force=True)
                    m=metrics(natural,row,p,q);f=check_forced(forced,row,p,q)
                    key=row["family"]+("-odd" if row["size"]%2 else "-even") if row["expected"] is not None else "unsupported"
                    s=summary.setdefault(key,{"cases":0,"correct":0,"exact_membership":0,"preferred":0,"joint":0,
                        "forced_correct":0,"forced_preferred":0,"native_forwards":0,"forced_native_forwards":0,
                        "owner_steps":0,"forced_owner_steps":0})
                    s["cases"]+=1;s["joint"]+=all(m[k] for k in ("correct","exact_membership","preferred"))
                    for k in ("correct","exact_membership","preferred","native_forwards","owner_steps"):s[k]+=m[k]
                    for k in ("correct","preferred","native_forwards","owner_steps"):s["forced_"+k]+=f[k]
                    records.append({"session":session,"case":_hash(row),"family":key,"natural":natural,"forced":forced})
                require(heads==list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,))),
                    "context frozen heads")
                before=v.calls;old=records[-1]["natural"];again=run(held[-1],f"held-{len(held)-1}")
                require(again["historical"] and v.calls==before and {k:v for k,v in again.items() if k!="historical"}==
                    {k:v for k,v in old.items() if k!="historical"},"context historical replay")
                results[session]=summary
            h=results[f"{order}-histogram"];c=results[f"{order}-constant"]
            gates[order]={"all_natural_joint":all(v["joint"]==v["cases"] for v in h.values()),
                "forced_correct_and_contextual_choice":all(v["forced_correct"]==v["forced_preferred"]==v["cases"] for v in h.values()),
                "above_constant":sum(v["joint"] for v in h.values())>sum(v["joint"] for v in c.values()),
                "owner_steps_saved":sum(v["owner_steps"] for v in h.values())<sum(v["forced_owner_steps"] for v in h.values()),
                "native_forwards_saved":sum(v["native_forwards"] for v in h.values())<sum(v["forced_native_forwards"] for v in h.values())}
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":160,"practice":80,"held":112,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"results":results,"gates":gates,
        "context_pass":all(all(v.values()) for v in gates.values()),
        "scope":"supplied two graph transport context symbols, same native input, contextual local activation/consent, forced practice/frozen natural held; no arbitrary semantic task discovery"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
