"""Fresh mixed causal peer participation, generic impulse vs constant control."""
import argparse
import json
import random
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import MIXED_POLICY,diagnostic_budget
from vibeweights.social_serial_mixed import MixedGraphPeer,MixedWspPeer,MixedParityPeer
from vibeweights.fragment_multiport import pack_ports,unpack_ports
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.graph_wsp_serial import serial_part
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_serial_peers import fixtures as previous
from probe_graph_acquired_competence import fixtures as acquired,historical_structures

CONTRACT="social-mixed-native-causal-v1"
FAMILIES=("graph","serial","parity","mixed","neither")
WANTED={"graph":["g"],"serial":["g","w"],"parity":["p"],"mixed":["g","p","w"],"neither":[]}
# Reserve dev164/165 graph structures by regenerating their preregistered
# curricula; this branch is independently based on dev163. The scripts
# below are inlined fixture-only equivalent definitions, no training code.
FIRST_PLAN=(("practice",8,8),("practice",10,8),("practice",11,8),("holdout",8,8),("holdout",10,8),("holdout",11,8),("size_ood",9,12),("size_ood",12,12),("structure_ood",8,12),("structure_ood",9,12))


def require(ok,why):
    if not ok:raise ContractError(why)


def prior_structures():
    with fixture_cache():
        seen=set(historical_structures())
        old,prior=acquired();require(prior==len(seen)==3114,"historical count")
        old_set={r["structure"] for r in old};seen.update(old_set)
        serial,prior=acquired(seed=160101,exclude_structures=old_set,pairs_per_split=8,packed=True)
        require(prior==3306 and len(serial)==64,"serial prior")
        seen.update(r["structure"] for r in serial)
        earlier=draw_rows(seen);seen.update(r["structure"] for r in earlier)
        peer,prior=previous();require(prior==len(seen)==3594,"peer prior")
        seen.update(r["structure"] for r in peer)
    social=draw_rows(seen,(("holdout",8,4),("holdout",10,8),("structure_ood",9,4)),seed=163101)
    seen.update(r["structure"] for r in social);require(len(seen)==3650,"social prior")
    for seed in (164101,164102):
        rows=draw_rows(seen,FIRST_PLAN,seed=seed);seen.update(r["structure"] for r in rows)
    require(len(seen)==4034,"pooling prior")
    # dev165 generator supplied separately, exact fixture algorithm and
    # seeds preserved; no dependency on its learned material.
    from vibeweights.serial_mixed_prior_fixtures import histories
    for cohort in histories(seen).values():
        for rows in cohort.values():seen.update(r["structure"] for r in rows)
    require(len(seen)==4706,"continual prior")
    return seen


def fixtures():
    seen=prior_structures()
    # 32 forced practice and 16 held per family. Four graph occurrences
    # across graph/serial/mixed per cycle; independent structures globally.
    rows=draw_rows(seen,(("practice",8,32),("practice",10,32),
                         ("holdout",8,16),("structure_ood",9,16)),seed=166101,max_payload=48)
    require(len(rows)==192 and all(len(r["payload"])<=48 for r in rows),"mixed graph fixture count/transport")
    gtrain=iter(r for r in rows if r["split"]=="practice")
    gheld=iter(r for r in rows if r["split"]!="practice")
    rng=random.Random(166001);out=[];bits_seen=set()
    for split,count,g in (("practice",32,gtrain),("held",16,gheld)):
        for i in range(count):
            fams=list(FAMILIES);rng.shuffle(fams)
            for family in fams:
                parts=[];expected=[];structures=[]
                if family in ("graph","mixed"):
                    row=next(g);parts.append(list(graph_part(row["payload"])));expected.append(float(2*row["reachability"]-1));structures.append(row["structure"])
                if family in ("serial","mixed"):
                    row=next(g);parts.append(list(serial_part(row["payload"])));expected.append(float(2*(row["reachable_count"]%2)-1));structures.append(row["structure"])
                if family in ("parity","mixed"):
                    # New length 17-20 avoids earlier short parity fixtures.
                    while True:
                        bits=tuple(rng.randrange(2) for _ in range(rng.randrange(17,21)))
                        if bits not in bits_seen:bits_seen.add(bits);break
                    parts.append(list(bits));expected.append(float(2*(sum(bits)%2)-1))
                while len(parts)<3:parts.append([99]);expected.append(0.)
                order=list(range(3));rng.shuffle(order)
                p=[parts[k] for k in order];e=[expected[k] for k in order]
                pack_ports(p);out.append({"episode":f"{split}-{i}-{family}","split":split,"family":family,
                    "parts":p,"expected":e,"structures":structures})
    require(next(gtrain,None) is None and next(gheld,None) is None,"mixed exact graph allocation")
    return out,len(seen)


def impulse(payload,kind):
    if kind=="constant":return [1.]
    # Generic normalized hashed histogram without intercept, same transform
    # for every leading numeric symbol (including inactive transport).
    bins=[0.]*32
    for p in unpack_ports(payload,3):bins[int(_hash(["leading-symbol-v1",p[0]])[:8],16)%32]+=1.
    x=torch.tensor(bins,dtype=torch.float32)
    return (x/x.norm()).tolist()


class Verifier:
    def __init__(self):self.target=();self.calls=0
    def set(self,r):self.target=tuple(r["expected"])
    def __call__(self,v):
        self.calls+=1
        n=sum(a!=0. for a in self.target)
        if not n:return False,0.
        return v==self.target,(sum(a==b and b!=0. for a,b in zip(v,self.target))-
            sum(a!=0. and b==0. for a,b in zip(v,self.target)))/max(n,3)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3);g.assert_live()
    w=LoopedParityCore(a.wsp_source,device="cpu");p=LoopedParityCore(a.wsp_source,device="cpu")
    bp=bridge_stage(root/"bridge",w,"paired")
    cores=[MixedGraphPeer("g",g),MixedWspPeer("w",w,Stitch(root/"bridge",expected_sha256=bp,receiver=w)),MixedParityPeer("p",p)]
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={}
    try:
        for mode in ("histogram","constant"):
            pop=SocialPopulation(db,cores,width=32 if mode=="histogram" else 1,credit_policy=MIXED_POLICY,
                impulse_source_sha256=_hash(["mixed-impulse-v1",mode]))
            def run(row,ep,*,learn=False,all_active=False,recall=True,cap=None):
                payload=pack_ports(row["parts"]);v.set(row)
                budget=diagnostic_budget(pop,payload,["g","p","w"]) if cap is None else cap
                return pop.run(mode,ep,impulse(payload,mode),payload,v,oracle_id="mixed",
                    learn=learn,all_active=all_active,recall=recall,serial_budget=budget)
            train=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]=="held"]
            first=next(r for r in train if r["family"]=="mixed");cap=diagnostic_budget(pop,pack_ports(first["parts"]),["g","p","w"]);cap["native_forwards"]-=1
            before=v.calls
            try:run(first,"bad-budget",all_active=True,cap=cap)
            except ContractError as e:require("aggregate budget" in str(e),"unexpected mixed refusal")
            else:raise ContractError("mixed cap-1 accepted")
            require(v.calls==before and not db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(mode,)).fetchone(),"mixed budget rollback")
            for row in train:
                rec=run(row,row["episode"],learn=True,all_active=True,recall=False)
                wanted=WANTED[row["family"]]
                require(rec["verified"]==(row["family"]!="neither") and
                    rec["released"]==(row["expected"] if wanted else None),"mixed forced practice correctness")
                require([k for k,vv in sorted(rec["serial_causal"]["participation_credit"].items()) if vv>0]==wanted,
                    "mixed actual causal practice credit")
            heads=list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(mode,)))
            by={k:{"cases":0,"correct_release":0,"exact_membership":0,"joint":0,"native_forwards":0,
                "forced_native_forwards":0,"owner_steps":0,"forced_owner_steps":0} for k in FAMILIES}
            for row in held:
                f=row["family"];wanted=WANTED[f];rec=run(row,row["episode"])
                forced=run(row,row["episode"]+"-forced",all_active=True)
                require(forced["released"]==(row["expected"] if wanted else None),"mixed held forced reference")
                ok=rec["released"]==(row["expected"] if wanted else None) and rec["verified"]==bool(wanted)
                exact=rec["members"]==wanted
                m=by[f];m["cases"]+=1;m["correct_release"]+=ok;m["exact_membership"]+=exact;m["joint"]+=ok and exact
                for field in ("native_forwards","owner_steps"):
                    m[field]+=rec["serial_causal"]["actual"][field];m["forced_"+field]+=forced["serial_causal"]["actual"][field]
                records.append({"family":f,"mode":mode,"natural":rec,"forced":forced})
            require(heads==list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(mode,))),"mixed frozen heads")
            last=records[-1]["natural"];before=v.calls;replay=run(held[-1],held[-1]["episode"])
            require(replay["historical"] and v.calls==before and {k:v for k,v in replay.items() if k!="historical"}==
                {k:v for k,v in last.items() if k!="historical"},"mixed historical evidence")
            results[mode]=by
    finally:db.close()
    h=results["histogram"];c=results["constant"]
    report={"status":"COMPLETED","contract":CONTRACT,"prior":prior,"new_graphs":192,"practice":160,"held":80,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"results":results,
        "gates":{"exact_release_and_membership":all(v["joint"]==16 for v in h.values()),
            "above_constant":sum(v["joint"] for v in h.values())>sum(v["joint"] for v in c.values()),
            "owner_steps_saved":sum(v["owner_steps"] for v in h.values())<sum(v["forced_owner_steps"] for v in h.values()),
            "native_work_not_increased":sum(v["native_forwards"] for v in h.values())<=sum(v["forced_native_forwards"] for v in h.values())},
        "scope":"supplied typed transport and generic impulse, three separate owners, forced practice/frozen held, no alternative-peer negotiation or registry"}
    report["mixed_social_pass"]=all(report["gates"].values())
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
