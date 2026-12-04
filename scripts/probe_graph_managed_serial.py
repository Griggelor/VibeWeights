"""Actual managed contextual serial qualification, learning and cold restart."""
import argparse
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import CONTEXT_POLICY,diagnostic_budget,METRICS
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer
from vibeweights.managed_serial_application import ManagedSerialApplication,qualify,IMPULSE
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_social_serial_adaptation import fixtures as adaptation_fixtures
from probe_graph_social_serial_discovery import fixtures as discovery_fixtures,prior_exclusions
from probe_graph_social_serial_context import Verifier,metrics

CONTRACT="managed-contextual-serial-evidence-v1"
ADAPT_PIN="67018bfd43735776eb50d5364cd37b1d807ec145e8fe92640e004ba50faf92b0"
DISCOVERY_PIN="c5a4c7fd6a85b73d6c1fc1bc9eb29395dbd2580e660749eb4e510ba8560c5c98"


def require(ok,why):
    if not ok:raise ContractError(why)


def fixtures(*,return_seen=False):
    with fixture_cache():
        seen=prior_exclusions();old,n=discovery_fixtures()
        require(n==len(seen)==5298 and _hash(old)==DISCOVERY_PIN,"managed exact dev170")
        seen.update(r["graph"]["structure"] for r in old if r["graph"] is not None)
        groups,n=adaptation_fixtures()
        require(n==len(seen)==5490 and _hash(groups)==ADAPT_PIN,"managed exact dev171")
        seen.update(r["graph"]["structure"] for rows in groups.values() for r in rows if r["graph"] is not None)
    require(len(seen)==5778,"managed historical exclusion")
    out={}
    for phase,seed,plan in (
        ("qualification",172101,(("practice",9,8),("practice",11,8))),
        ("practice",172102,(("practice",9,24),("practice",11,24))),
        ("held",172103,(("holdout",8,8),("holdout",9,8),("holdout",10,8),("holdout",11,8),
                         ("holdout",12,8),("structure_ood",9,8)))):
        rows=draw_rows(seen,plan,seed=seed,max_payload=126);audit_rows(rows,seen,plan)
        seen.update(r["structure"] for r in rows);pairs=defaultdict(list)
        for r in rows:pairs[(r["split"],r["size"],r["pair_id"])].append(r)
        counts=defaultdict(int);cohort=[]
        for (sp,n,pair),rs in pairs.items():
            tag=21+counts[(sp,n)]%2;counts[(sp,n)]+=1
            require(len(rs)==2,"managed matched pair")
            for r in rs:
                k=r["reachable_count"] if tag==21 else n-r["reachable_count"]
                cohort.append({"phase":phase,"family":"reachable" if tag==21 else "unreachable",
                    "size":n,"graph":r,"payload":[tag,*r["payload"]],"expected":float(2*(k%2)-1)})
        if phase!="qualification":
            for i in range(16):
                cohort.append({"phase":phase,"family":"unsupported","size":0,"graph":None,
                    "payload":[98,172000+i+(16 if phase=="held" else 0)],"expected":None})
        random.Random(seed+1).shuffle(cohort);out[phase]=cohort
    require(len(seen)==6002 and len(out["qualification"])==32 and len(out["practice"])==len(out["held"])==112,
        "managed fixture allocation")
    return (out,frozenset(seen)) if return_seen else out


def refuse(fn,fragment):
    try:fn()
    except ContractError as e:require(fragment in str(e),"unexpected refusal "+str(e))
    else:raise ContractError("managed missing refusal "+fragment)


def stored(db,session,ep):
    raw,sha=db.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,ep)).fetchone()
    r=json.loads(raw);require(_hash(r)==sha,"managed test receipt");return r


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    data=fixtures();_write(root/"fixtures.json",data)
    wsp=root/"wsp"
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        dest=wsp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.wsp_source/name,dest)
    gp=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=gp,count=3);g.assert_live()
    wa=LoopedParityCore(wsp,device="cpu");wb=LoopedParityCore(wsp,device="cpu")
    ap=bridge_stage(root/"paired",wa,"paired");bp=bridge_stage(root/"swapped",wb,"swapped")
    paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa);swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        for order,p,q in (("paired-first","a","z"),("swapped-first","z","a")):
            session=order
            cores=[ContextGraphPeer("g",g),ContextWspPeer(p,wa,paired),ContextWspPeer(q,wb,swapped)]
            pop=SocialPopulation(db,cores,width=32,credit_policy=CONTEXT_POLICY,impulse_source_sha256=IMPULSE)
            budgets=[diagnostic_budget(pop,r["payload"],["g","a","z"]) for rs in data.values() for r in rs]
            budget={"contract":budgets[0]["contract"],**{k:max(b[k] for b in budgets) for k in METRICS}}
            cap=g.required_weight_bytes+wa.required_weight_bytes+wb.required_weight_bytes+192
            proof=qualify(db,session,material_root=root,cores=cores,cases=[r["payload"] for r in data["qualification"]],
                weight_budget_bytes=cap,serial_budget=budget)
            require(proof["qualified"] and proof["receivers"]=={"21":[p],"22":[q]},"managed actual qualification")
            def app(**overrides):
                kwargs={"material_root":root,"materials":proof["materials"],"qualification_sha256":proof["sha256"],
                    "oracle":v,"oracle_id":"managed","verifier_sha256":"8"*64,"weight_budget_bytes":cap,
                    "serial_budget":budget,"empty_shots":2}
                kwargs.update(overrides);return ManagedSerialApplication(db,session,**kwargs)
            refuse(lambda:app(weight_budget_bytes=cap-1),"weight budget")
            refuse(lambda:app(qualification_sha256="0"*64),"missing record")
            # Verify same-mode, technically compatible receivers do not pass
            # the independent two-context competence qualification.
            if order=="paired-first":
                duplicate=Stitch(root/"paired",expected_sha256=ap,receiver=wb)
                bad=[ContextGraphPeer("g",g),ContextWspPeer("a",wa,paired),ContextWspPeer("z",wb,duplicate)]
                badproof=qualify(db,"negative",material_root=root,cores=bad,
                    cases=[r["payload"] for r in data["qualification"]],weight_budget_bytes=cap,serial_budget=budget)
                require(not badproof["qualified"],"managed negative qualification")
                refuse(lambda:ManagedSerialApplication(db,"negative",material_root=root,materials=badproof["materials"],
                    qualification_sha256=badproof["sha256"],oracle=v,oracle_id="managed",verifier_sha256="8"*64,
                    weight_budget_bytes=cap,serial_budget=budget),"qualification rejected")
                duplicate.t.clear()
            # Release all staged weights and bridge tensors before loading
            # managed copies. Test exactly one resident handle at a time.
            g.release_weights();wa.release_weights();wb.release_weights();paired.t.clear();swapped.t.clear()
            managed=app();require(managed.resources()["resident_bytes"]==0,"managed cold construction")
            before=v.calls;row=data["practice"][0];v.set(row)
            refuse(lambda:managed.run("cold",row["payload"],learn=True),"explicit preparation")
            require(v.calls==before,"managed cold no oracle")
            # Work refusal before oracle or history. Use a separate cold
            # handle with zero subsets; no model allocation until prepare.
            small={**budget,"subsets":0}
            denied=app(serial_budget=small);denied.prepare()
            refuse(lambda:denied.run("cap",row["payload"],learn=True),"aggregate budget")
            require(v.calls==before and not db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(session,)).fetchone(),
                "managed aggregate refusal rollback")
            require(denied.release()["resident_bytes"]==0,"managed denied handle released")
            managed.prepare();require(managed.resources()["resident_bytes"]==cap,"managed weight accounting")
            refuse(lambda:managed.run("overlap",data["qualification"][0]["payload"],learn=True),"qualification overlap")
            for i,row in enumerate(data["practice"]):
                v.set(row);seed=int(_hash(["managed-serial-practice-v1",i])[:16],16)%2**63
                res=managed.run(f"practice-{i}",row["payload"],learn=True,seed=seed)
                rr=stored(db,session,f"practice-{i}")
                require(res["output"]==rr["released"],"managed verified release")
                records.append({"session":session,"phase":"practice","case":_hash(row),"receipt_sha256":res["receipt_sha256"]})
            summary={}
            heads=list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,)))
            for i,row in enumerate(data["held"]):
                ep=f"held-{i}";v.set(row);res=managed.run(ep,row["payload"]);rr=stored(db,session,ep);m=metrics(rr,row,p,q)
                s=summary.setdefault(row["family"],{"cases":0,"correct":0,"joint":0,"native_forwards":0})
                s["cases"]+=1;s["correct"]+=m["correct"];s["joint"]+=all(m[k] for k in ("correct","exact_membership","preferred"))
                s["native_forwards"]+=m["native_forwards"]
                require(not rr["updates"] and not rr["shot_ids"] and res["output"]==rr["released"],"managed held frozen")
                records.append({"session":session,"phase":"held","case":_hash(row),"receipt_sha256":res["receipt_sha256"]})
            require(heads==list(db.db.execute("SELECT * FROM social_heads_v1 WHERE session=? ORDER BY owner,peer,revision",(session,))),
                "managed frozen heads")
            checkpoint=managed.checkpoint();require(managed.release()["resident_bytes"]==0,"managed released all owner weights")
            def restore(**overrides):
                kwargs={"material_root":root,"oracle":v,"oracle_id":"managed","verifier_sha256":"8"*64}
                kwargs.update(overrides);return ManagedSerialApplication.restore(db,session,checkpoint,**kwargs)
            refuse(lambda:restore(verifier_sha256="9"*64),"checkpoint identity")
            # Corrupt an early, non-tail workspace and restore must refuse
            # before loading any material.
            first=stored(db,session,"practice-0")["serial_causal"]["attempts"][0]
            db.db.execute("UPDATE serial_workspace_receipts_v1 SET sha=? WHERE scope=?",("0"*64,first["scope"]));db.db.commit()
            refuse(restore,"receipt missing/pin")
            db.db.execute("UPDATE serial_workspace_receipts_v1 SET sha=? WHERE scope=?",(first["workspace_sha256"],first["scope"]));db.db.commit()
            restored=restore();require(restored.resources()["resident_bytes"]==0,"managed descriptor-only restore")
            last=data["held"][-1];v.set(last);before=v.calls
            refuse(lambda:restored.run("held-111",last["payload"]),"explicit preparation")
            restored.prepare();rr=restored.run("held-111",last["payload"])
            require(rr["historical"] and rr["receipt_sha256"]==records[-1]["receipt_sha256"] and v.calls==before,
                "managed exact replay no oracle")
            fresh=restored.run("fresh",last["payload"])
            require(fresh["output"]==rr["output"] and not fresh["historical"],"managed fresh restart")
            refuse(restore,"stale checkpoint boundary")
            restored.release()
            results[session]={"held":summary,"owned_weight_bytes":cap,"qualification":proof["sha256"],"checkpoint":checkpoint,
                "cold_restore":True,"history_replay":True,"fresh_restart":True,"corrupt_workspace_refused":True,
                "stale_checkpoint_refused":True,"budget_rollback":True}
            gates[session]={"natural_all":all(s["joint"]==s["cases"] for s in summary.values()),
                "unsupported_zero_work":summary["unsupported"]["native_forwards"]==0}
            # Reconstruct only the original staging peers for the next ID
            # assignment. No learned application head is copied or reset.
            if order=="paired-first":
                g.assert_live();wa.assert_live();wb.assert_live()
                paired=Stitch(root/"paired",expected_sha256=ap,receiver=wa)
                swapped=Stitch(root/"swapped",expected_sha256=bp,receiver=wb)
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"prior":5778,"new_graphs":224,"qualification":32,
        "practice":112,"held":112,"dataset_sha256":_hash(data),"records_sha256":_hash(records),
        "results":results,"gates":gates,"negative_qualification_refused":True,
        "managed_serial_pass":all(all(v.values()) for v in gates.values()),
        "scope":"independently owned contextual CPU reference peers, trusted qualification and bounded managed lifecycle, not general autonomous admission or GPU/UMA acceptance"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
