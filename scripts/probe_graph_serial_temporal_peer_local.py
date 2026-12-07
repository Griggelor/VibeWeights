"""Actual local temporal peer ABI verification; not population execution."""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.serial_temporal_readout import TemporalCandidate
from vibeweights.serial_temporal_peer import (TemporalSkillPeer,NEW_OWNER,SELECTED,SEAL,QUALIFICATION,
                                              LOGICAL_BUFFER_BYTES,groups,qualified)
from vibeweights.serial_shortest_skill import checker

MATERIAL="00e26f8cd5ff1d64685b9fb4db747bc9d5d3d6142f37cbd9405485c890f7a409"
TOPOLOGY="140c060006efc7d9b988e87e47c15312a2efbb10857aed0a15d88d9d267af032"
REVISION="2aee01c6f92a895d0f6fa3859b11d5d4d416d53b7e7a1e4dda73fc15a6706430"
ROWS="8ef85b1827b4a7436f6623f1a003ff33d4cfce55a51cc145a41e97780632a68f"

def refusal(call,why):
    try:call()
    except ContractError as e:
        require(why in str(e),"temporal peer expected refusal reason")
        return True
    raise ContractError("temporal peer expected refusal")

def measure(material,topology,revision,out):
    require(digest(material)==MATERIAL and digest(topology)==TOPOLOGY and digest(revision)==REVISION,
            "temporal peer exact original artifacts")
    with zipfile.ZipFile(topology) as z:
        report=json.loads(z.read("qualified/report.json"));rows=json.loads(z.read("cohort/held.json"))
    require(_hash(report)==QUALIFICATION and _hash(rows)==ROWS and len(rows)==158,
            "temporal peer exact prior diagnostic cases")
    with tempfile.TemporaryDirectory(prefix="dev232-peer-") as tmp:
        root=Path(tmp);path=root/"candidate";path.mkdir()
        with zipfile.ZipFile(material) as z:
            seal=json.loads(z.read("staged/seal.json"))
            for f in ("manifest.json","weights.safetensors"):
                (path/f).write_bytes(z.read("staged/candidates/227001-trained/"+f))
        require(_hash(seal)==SEAL,"temporal peer original seal")
        with zipfile.ZipFile(revision) as z:(root/"live.sqlite").write_bytes(z.read("live.sqlite"))
        dbpin=digest(root/"live.sqlite");db=sqlite3.connect((root/"live.sqlite").as_uri()+"?mode=ro",uri=True)
        try:
            event=json.loads(db.execute("SELECT record FROM serial_evolved_perception_event_v1").fetchone()[0])
            session=event["session"]
            # Use one actual valid prior input for each old exposed context and
            # opaque symbol; no synthetic old positive control is claimed.
            old={}
            for raw, in db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC",(session,)):
                payload=json.loads(raw)["payload"]
                if payload[0] in (21,22,23,24,98):old.setdefault(payload[0],payload)
                if len(old)==5:break
            require(set(old)=={21,22,23,24,98},"temporal peer exact historical control coverage")
        finally:db.close()
        child=TemporalCandidate(path,expected_sha256=SELECTED);peer=TemporalSkillPeer(NEW_OWNER,child,report,seal)
        before=child.pin;records=[]
        for row in rows:
            p=row["payload"];c=peer.cost(p);y,n,b=peer.resolve(None,None,p)
            require(n==c["native_forwards"]==11 and b==c["buffer_bytes"]==LOGICAL_BUFFER_BYTES,
                    "temporal peer actual local cost")
            records.append({"payload_sha256":_hash(p),"signed_output":y,"native_forwards":n,
                            "logical_buffer_bound":b,"correct":checker(p,int(y==1.))})
        controls=[]
        for tag,p in sorted(old.items()):
            v=peer.resolve(None,None,p);require(v==(0.,0,0),"temporal peer old local abstention")
            controls.append({"tag":tag,"payload_sha256":_hash(p),"result":list(v)})
        invalid=refusal(lambda:peer.resolve(None,None,[26,0]),"reachability input")
        fake=refusal(lambda:qualified({**report,"qualification_pass":False},seal),"external qualification pin")
        wrong_request=refusal(lambda:peer.resolve(None,"unexpected",rows[0]["payload"]),"no request")
        child.assert_live();identity=peer.artifact_sha256;child.t.clear()
        cold=TemporalSkillPeer(NEW_OWNER,TemporalCandidate(path,expected_sha256=SELECTED),report,seal)
        cold_match=cold.artifact_sha256==identity and cold.child.pin==before and all(
            cold.resolve(None,None,r["payload"])[0]==v["signed_output"] for r,v in zip(rows[:2],records[:2]))
        cold.child.t.clear()
        gates={"exact_cases":len(records)==158,"all_correct":all(r["correct"] for r in records),
               "native_forward_count":sum(r["native_forwards"] for r in records)==1738,
               "old_opaque_abstention":len(controls)==5,"invalid_refused":invalid,"false_qualification_refused":fake,
               "unexpected_request_refused":wrong_request,"cold_restore":cold_match,
               "source_unchanged":digest(root/"live.sqlite")==dbpin,
               "candidate_file_unchanged":digest(path/"weights.safetensors")=="734275569bf16a0dceb94bf47323b2f4e888d78008cc07d0eef7b147b99d5032"}
        require(all(gates.values()),"temporal peer local ABI gates")
    result={"contract":"dev232-local-temporal-native-peer-v1","status":"COMPLETED","measurement_pass":True,
            "gates":gates,"candidate_sha256":SELECTED,"peer_sha256":identity,"qualification_sha256":QUALIFICATION,
            "cases":158,"correct":sum(r["correct"] for r in records),"native_forwards":1738,
            "cold_restore_native_forwards":22,"logical_buffer_bound_per_invocation":LOGICAL_BUFFER_BYTES,
            "records_sha256":_hash(records),"controls":controls,"full_application_readback":False,
            "native_population_episodes":0,"learning_authorized":False,"admission_authorized":False}
    out.mkdir(parents=True,exist_ok=False);_write(out/"report.json",result);_write(out/"records.json",records)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("material","topology","revision","output"):p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2);print(json.dumps(measure(a.material,a.topology,a.revision,a.output),indent=2))
