"""Actual local activation component check; deliberately not assimilation.

Use reconstructed actual heads and the exact temporal peer. Execute only
that peer's solo output when the generic selection includes it. Other
owners are NOT executed; no full-group outcome or population receipt.
Read practice only. Never read or evaluate the new held partition.
"""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_perception_migration import encode
from vibeweights.social_serial import require
from vibeweights.serial_temporal_readout import TemporalCandidate
from vibeweights.serial_temporal_peer import TemporalSkillPeer,NEW_OWNER,SELECTED,SEAL,QUALIFICATION,expanded_heads
from vibeweights.serial_seven_local_learning import select,step
from probe_graph_serial_seventh_snapshot_preflight import snapshot,REVISION_ZIP,MATERIAL_ZIP
from probe_graph_serial_seven_assimilation_cohort import expected

TOPOLOGY="140c060006efc7d9b988e87e47c15312a2efbb10857aed0a15d88d9d267af032"
COHORT="f401302233041a07b66c81b58f022866f6b2ac68db0818dc516fede62ad0252c"
PRACTICE="d4e3dd6bdb3621c44e05302a080220c8887345a6d68c72ee9bdf94c9bfdfb751"
PROJECTED="23216c66e73163db1db47e5a51e9bf1f73661fea0ef4a70e9594528807584e5d"
CONTRACT="dev234-local-activation-component-v1"

def arm(peer,bases,registry,practice,mode):
    heads=dict(bases);owners={o for o,p in heads if p==""}
    previous=_hash([CONTRACT,mode,PROJECTED,PRACTICE]);records=[];updates=[];forwards=0
    for i,r in enumerate(practice):
        p=r["payload"];z=encode(registry,p);seed=int(_hash([234101,"practice",i])[:16],16)%2**63
        chosen=select(heads,z,owners,seed=seed,explore=True)
        ran=NEW_OWNER in chosen["members"];before=_head_pin(heads);update=None;output=None
        if ran:
            y,n,b=peer.resolve(None,None,p);forwards+=n
            truth=expected(p);require(truth==r["expected"],"activation component independent practice label")
            # Actual solo versus empty credit. No full-group or partner evidence.
            reward=1. if truth is not None and y==truth else -1. if y!=0. else 0.
            output={"signed":y,"native_forwards":n,"logical_buffer_bound":b,"solo_credit":reward}
            if mode=="plastic":
                heads[NEW_OWNER,""],update=step(heads[NEW_OWNER,""],z,reward,episode=f"practice-{i}",
                                                owner=NEW_OWNER,previous_sha256=previous)
                updates.append(update)
        require(all(heads[k]==v for k,v in bases.items() if k!=(NEW_OWNER,"")),"activation component inherited heads")
        rec={"episode":f"practice-{i}","payload_sha256":_hash(p),"family":r["family"],
             "selection":chosen,"new_peer_solo":output,"update":update,"before":before,
             "after":_head_pin(heads),"previous_sha256":previous}
        previous=_hash(rec);records.append({"record":rec,"sha256":previous})
    retrospective={}
    for family in ("21","22","23","24","26","opaque"):
        rows=[r for r in practice if r["family"]==family]
        retrospective[family]={"cases":len(rows),"new_self_activated":sum(
            NEW_OWNER in select(heads,encode(registry,r["payload"]),owners,seed=0,explore=False)["self_activated"]
            for r in rows)}
    return {"arm":mode,"records":records,"steps":updates,"native_forwards":forwards,
            "actual_solo_calls":sum(v["record"]["new_peer_solo"] is not None for v in records),
            "positive_steps":sum(v["record"]["reward"]==1. for v in updates),
            "final_head":list(heads[NEW_OWNER,""][0]),"final_heads_sha256":_head_pin(heads),
            "retrospective_practice_selection":retrospective,"final_record_sha256":previous}

def measure(revision,material,topology,cohort,out):
    require(digest(revision)==REVISION_ZIP and digest(material)==MATERIAL_ZIP
            and digest(topology)==TOPOLOGY and digest(cohort)==COHORT,"activation component exact artifacts")
    with zipfile.ZipFile(cohort) as z:practice=json.loads(z.read("cohort/practice.json"))
    require(_hash(practice)==PRACTICE and len(practice)==128,"activation component exact practice only")
    with zipfile.ZipFile(topology) as z:proof=json.loads(z.read("qualified/report.json"))
    require(_hash(proof)==QUALIFICATION,"activation component exact prior qualification")
    with tempfile.TemporaryDirectory(prefix="dev234-local-") as tmp:
        root=Path(tmp);path=root/"candidate";path.mkdir()
        with zipfile.ZipFile(material) as z:
            seal=json.loads(z.read("staged/seal.json"))
            for f in ("manifest.json","weights.safetensors"):
                (path/f).write_bytes(z.read("staged/candidates/227001-trained/"+f))
        require(_hash(seal)==SEAL,"activation component exact seal")
        with zipfile.ZipFile(revision) as z:
            dbpath=root/"live.sqlite";dbpath.write_bytes(z.read("live.sqlite"));report=json.loads(z.read("report.json"))
        dbpin=digest(dbpath);db=sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)
        try:event,grant,heads,steps,count=snapshot(db,report)
        finally:db.close()
        bases=expanded_heads(heads,grant["owners"]);require(_head_pin(bases)==PROJECTED,"activation component exact initial heads")
        peer=TemporalSkillPeer(NEW_OWNER,TemporalCandidate(path,expected_sha256=SELECTED),proof,seal)
        before=peer.child.pin
        arms={m:arm(peer,bases,event["registry"],practice,m) for m in ("plastic","frozen")}
        peer.ready();require(peer.child.pin==before and digest(dbpath)==dbpin,"activation component source unchanged")
        peer.child.t.clear()
    p=arms["plastic"];f=arms["frozen"]
    gates={"exact_initial_heads":_head_pin(bases)==PROJECTED,"practice_only":True,
           "plastic_actual_positive_updates":p["positive_steps"]>0,
           "plastic_new_activation":p["retrospective_practice_selection"]["26"]["new_self_activated"]==56,
           "frozen_no_activation":f["retrospective_practice_selection"]["26"]["new_self_activated"]==0,
           "old_contexts_neutral":all(p["retrospective_practice_selection"][k]["new_self_activated"]==0 for k in ("21","22","23","24","opaque")),
           "frozen_no_update":not f["steps"] and f["final_heads_sha256"]==PROJECTED}
    result={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
            "component_pass":all(gates.values()),"gates":gates,"practice_sha256":PRACTICE,
            "initial_heads_sha256":PROJECTED,"candidate_sha256":SELECTED,"source_database_sha256":dbpin,
            "source_unchanged":True,"held_accessed":False,"old_peer_native_execution":False,
            "full_application_readback":False,"native_population_episodes":0,
            "natural_assimilation_established":False,"admission_authorized":False,
            "arms":{k:{j:v[j] for j in ("native_forwards","actual_solo_calls","positive_steps","final_head",
                                       "final_heads_sha256","retrospective_practice_selection","final_record_sha256")}
                    |{"local_steps":len(v["steps"])} for k,v in arms.items()},"records_sha256":_hash(arms)}
    out.mkdir(parents=True,exist_ok=False);_write(out/"report.json",result);_write(out/"records.json",arms)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("revision","material","topology","cohort","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);print(json.dumps(measure(a.revision,a.material,a.topology,a.cohort,a.output),indent=2))
