"""Actual independent Graph/WSP peer transport, with real coalition reruns.

Experimental reference driver; fixed protocol phases and explicit membership
interventions, not integrated SocialPopulation scheduling or learned routing.
The numerical producer never emits a final answer. Removing it must rerun the
receiver without a grant, not subtract a zero output from cached full output.
"""
import argparse
import json
from pathlib import Path
import sqlite3

import torch

from vibeweights.abi import ContractError
from vibeweights.fixture_memo import fixture_cache
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.majority_curriculum import draw_rows
from vibeweights.reachability_protocol import decode
from vibeweights.reachability_weights import stage as direct_stage,encode_input
from vibeweights.reachability_learned_gates import stage as trained_stage,teacher_examples
from vibeweights.graph_native_core import GraphNativeCore,WORKSPACE
from vibeweights.graph_wsp_serial import SLOT
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.native_buffer_budget import require_bytes
from vibeweights.serial_workspace import SerialWorkspace,WorkspaceLimits,install_journal,persist,read_receipt
from probe_graph_acquired_competence import fixtures as acquired,historical_structures

CONTRACT="graph-independent-serial-peer-reference-v1"
PLAN=(("holdout",8,4),("holdout",10,4),("structure_ood",9,4))
ARMS={"full":("g","w"),"without-producer":("w",),"without-receiver":("g",),"empty":()}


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
        require(len(seen)==3370,"curriculum prior")
        earlier=draw_rows(seen);require(len(earlier)==224,"curriculum fixtures")
        seen.update(r["structure"] for r in earlier)
    require(len(seen)==3594,"independent peer exclusion count")
    rows=draw_rows(seen,PLAN,seed=162101)
    require(len(rows)==24,"independent peer fixtures")
    return rows,len(seen)


class Work:
    def __init__(self,eligible):
        self.caps={"graph":int("g" in eligible),"bridge":int("w" in eligible),"wsp":int("w" in eligible)}
        self.calls=dict.fromkeys(self.caps,0)
    def charge(self,key):
        require(self.calls[key]<self.caps[key],"serial reference forward budget")
        self.calls[key]+=1


class GraphPeer:
    id="g"
    def __init__(self,core):
        self.core=core
        self.sha=_hash(["graph-state-producer-v1",core.artifact_sha256])
    def publish(self,ws,payload,work,cap):
        n,*_=decode(payload)
        require_bytes(WORKSPACE,self.core._workspace(1),cap)
        work.charge("graph")
        self.core.assert_live()
        state=self.core._kernel.forward(encode_input(payload)[None,:],return_state=True)[0,:n]
        return ws.publish(self.id,port="p",space=SLOT,revision=1,width=n,validity="VALID",value=state)
    def consent(self,ws,offer):
        choices=ws.compatible_requests(self.id,offer)
        # One compatible request is a bounded local consent rule; ambiguous
        # requests are not resolved by the host or a task-specific router.
        if len(choices)==1:ws.grant(self.id,offer,choices[0])


class WspPeer:
    id="w"
    def __init__(self,receiver,bridge):
        self.receiver=receiver;self.bridge=bridge
        self.sha=_hash(["wsp-state-receiver-v1",receiver.provenance,bridge.sha])
    def request(self,ws,payload):
        n,*_=decode(payload)
        return ws.request(self.id,port="p",space=SLOT,revision=1,width=n)
    def resolve(self,ws,request,n,work,cache_cap,bridge_cap):
        offer=ws.granted_offer(self.id,request)
        if offer is None:return None
        require_bytes("serial reference bridge",8*n*(1+6+6),bridge_cap)
        require_bytes("LoopedWSP K/V cache",self.receiver.cache_payload_bytes(n+1,n),cache_cap)
        work.charge("bridge");work.charge("wsp")
        state=ws.consume(self.id,offer,request)
        result=self.receiver.forward_embeddings(self.bridge.forward(state),cache_budget_bytes=cache_cap)
        require(result["id"] in (0,1) and result["tokens"]==n+1 and result["loops"]==n,"serial reference receiver")
        return result["id"]


def run_case(db,mode,index,payload,expected,producer,receiver,arm,eligible):
    owners={"g":producer.sha,"w":receiver.sha};n=decode(payload)[0]
    ws=SerialWorkspace(session=mode,episode=f"case-{index}",attempt=arm,population_sha256=_hash(owners),
        payload_sha256=_hash(payload),owners=owners,eligible=eligible,
        limits=WorkspaceLimits(offers=1,requests=1,events=4,width=n,published_bytes=4*n))
    work=Work(eligible)
    gcap=producer.core._workspace(1);wcap=receiver.receiver.cache_payload_bytes(n+1,n);bcap=8*n*(1+6+6)
    # Technical phase execution only; local peers publish/request/consent.
    # No oracle or expected answer is available to these calls.
    request=receiver.request(ws,payload) if "w" in eligible else None
    offered=producer.publish(ws,payload,work,gcap) if "g" in eligible else None
    if offered is not None:producer.consent(ws,offered)
    candidate=receiver.resolve(ws,request,n,work,wcap,bcap) if request is not None else None
    receipt=ws.finish()
    verified=candidate is not None and candidate==expected
    result={"scope":ws.scope,"mode":mode,"case":index,"arm":arm,"eligible":list(eligible),
        "candidate":candidate,"verified":verified,"released":candidate if verified else None,
        "work":dict(work.calls),"published_bytes":receipt["published_bytes"],"consumed":len(receipt["consumed"])}
    db.execute("BEGIN IMMEDIATE")
    try:
        result["receipt_sha256"]=persist(db,ws)
        db.execute("INSERT INTO results VALUES(?,?,?)",(ws.scope,json.dumps(result,sort_keys=True),_hash(result)))
        db.commit()
    except BaseException:
        db.rollback();raise
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    db=sqlite3.connect(root/"workspace.sqlite");install_journal(db)
    db.execute("CREATE TABLE results(scope TEXT PRIMARY KEY,result TEXT NOT NULL,sha TEXT NOT NULL)")
    records=[];arms={}
    try:
        for mode in ("direct","trained"):
            directory=root/mode;directory.mkdir()
            gpin=(direct_stage(directory/"graph",id="g") if mode=="direct" else
                trained_stage(directory/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples()))
            g=GraphPeer(GraphNativeCore(directory/"graph",expected_sha256=gpin,count=3))
            kernel=LoopedParityCore(a.wsp_source,device="cpu")
            bp=bridge_stage(directory/"bridge",kernel,"paired")
            w=WspPeer(kernel,Stitch(directory/"bridge",expected_sha256=bp,receiver=kernel))
            g.core.assert_live()
            owned=g.core.resident_weight_bytes()+kernel.parameter_bytes()+96
            require(owned==g.core.required_weight_bytes+kernel.required_weight_bytes+96,"independent owned weights")
            # Refusal before the graph forward, independent of social policy.
            n=decode(rows[0]["payload"])[0];bad=SerialWorkspace(session=mode,episode="budget",attempt="refuse",
                population_sha256=_hash({"g":g.sha,"w":w.sha}),payload_sha256=_hash(rows[0]["payload"]),
                owners={"g":g.sha,"w":w.sha},eligible=("g","w"))
            badwork=Work(("g","w"))
            try:g.publish(bad,rows[0]["payload"],badwork,g.core._workspace(1)-1)
            except ContractError:pass
            else:raise ContractError("graph cap-1 accepted")
            require(badwork.calls["graph"]==0 and not bad.finish()["events"],"graph refusal side effect")
            outcomes=[]
            for i,row in enumerate(rows):
                expected=row["reachable_count"]%2 # independent evaluator label only
                case={name:run_case(db,mode,i,row["payload"],expected,g,w,name,eligible) for name,eligible in ARMS.items()}
                require(all(case[k]["candidate"] is None and case[k]["released"] is None for k in ARMS if k!="full"),
                    "missing peer must abstain")
                require(case["full"]["work"]=={"graph":1,"bridge":1,"wsp":1} and case["full"]["consumed"]==1,
                    "actual serial full work")
                require(case["without-receiver"]["work"]=={"graph":1,"bridge":0,"wsp":0} and
                    case["without-producer"]["work"]==case["empty"]["work"]=={"graph":0,"bridge":0,"wsp":0},
                    "real rerun work; no cached vector subtraction")
                records.extend(case.values())
                outcomes.append(bool(case["full"]["verified"] and not any(case[k]["verified"] for k in ARMS if k!="full")))
            arms[mode]={"verified":sum(r["verified"] for r in records if r["mode"]==mode and r["arm"]=="full"),
                "causally_joint":sum(outcomes),"cases":len(outcomes),"owned_weight_bytes":owned,
                "graph_cap_minus_one_refused":True,"graph_forwards":sum(r["work"]["graph"] for r in records if r["mode"]==mode),
                "wsp_forwards":sum(r["work"]["wsp"] for r in records if r["mode"]==mode)}
            g.core.release_weights();kernel.release_weights()
    finally:db.close()
    db=sqlite3.connect(root/"workspace.sqlite")
    try:
        for result in records:
            stored,sha=db.execute("SELECT result,sha FROM results WHERE scope=?",(result["scope"],)).fetchone()
            require(json.loads(stored)==result and sha==_hash(result),"serial persisted result pin")
            read_receipt(db,result["scope"],expected_sha256=result["receipt_sha256"])
    finally:db.close()
    report={"status":"COMPLETED","contract":CONTRACT,"new_graphs":len(rows),"prior_excluded_structures":prior,
        "dataset_sha256":_hash(rows),"records_sha256":_hash(records),"records":len(records),"arms":arms,
        "receipt_reload_exact":True,"reference_pass":all(v["verified"]==v["causally_joint"]==24 for v in arms.values()),
        "scope":"two separately owned real native peers, fixed protocol driver and explicit causal membership interventions; no learned routing, managed registry or production integration"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))


if __name__=="__main__":main()
