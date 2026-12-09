"""Material-bound seven-owner experiment, separate from full historical replay.

Restore exact actual peer materials and snapshot heads, not a population
grant. Use the existing native workspace and matched experiment. No
historical application replay or persistent admission claim.
"""
import argparse,json,sqlite3,tempfile,zipfile
from pathlib import Path
import torch
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.graph_wsp_stitch import Stitch
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer
from vibeweights.serial_variation_acquisition import AcquiredVariation
from vibeweights.serial_assimilation import AcquiredReadoutPeer
from vibeweights.serial_second_readout import SecondSkillCandidate
from vibeweights.serial_second_peer import SecondSkillPeer
from vibeweights.serial_temporal_readout import TemporalCandidate
from vibeweights.serial_temporal_peer import TemporalSkillPeer,NEW_OWNER,expanded_heads,plan
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_seven_frozen_diagnostic import BUDGET,CONTRACT as FROZEN,inspect_groups
from vibeweights.serial_seven_social_experiment import CONTRACT,experiment,schedule,oracle_for
from vibeweights.serial_frozen_shortest_baseline import assess
from probe_graph_serial_seventh_snapshot_preflight import snapshot,HEAD_PIN,REVISION_ZIP,MATERIAL_ZIP
from probe_graph_serial_seven_assimilation_cohort import audit,expected

PINS={
"source":"81f90ce846f6bf752f6602fc6df85d3f6ba5147d6a73646bf0b7068b6854d2dc",
"models":"ab0530c8a96a75f610ccfe9f43ab0ef586451fffd798017be3a75dc875189fd1",
"staged":"7cfc00affdf1ec28c9548a8dc777a35c7e04d54cf5a50cf062bdc8ee8f1130d6",
"qualification":"919bb62a040ab957a4cfe46c5dfef60be557ed49d09ae9fe79f90c571db7a53c",
"revision":REVISION_ZIP,"material":MATERIAL_ZIP,
"topology":"140c060006efc7d9b988e87e47c15312a2efbb10857aed0a15d88d9d267af032",
"cohort":"f401302233041a07b66c81b58f022866f6b2ac68db0818dc516fede62ad0252c"}
PROJECTED="23216c66e73163db1db47e5a51e9bf1f73661fea0ef4a70e9594528807584e5d"
SECOND_REPORT="27d25bced959a1304ea651762d7ddbc2bc9e24d9fdfdc9c577d072b637a1b85f"
SECOND_SEAL="45bcb02beb8727ab056e97727cac38de0179729dd7a3b3ac54e88d99add87f9d"
FIRST="562eea2505689d86ca311d1ceb1ba6c7213edfabe28ad90cea3a6e5bddde1d71"
SECOND="122e02a9a1fb4e1a09dd65ddb77ef06f571a33addc292fafd29563b61420e8b8"
TEMPORAL="e0ad9593ed01c55caf30873b594a73b0876c99c10a9c2ba9d3d92b08a2c43470"
TEMPORAL_PEER="30ab501658da6e6678e673bf5cdd170896ea7a9af86a47aacabfc0bbeb436949"
COHORT="f41e03a06f361ecb9c0b9e288f63d153117db416728917b1ce768a3400972e3d"

def copy_files(archive,prefix,target,names):
    target.mkdir(parents=True,exist_ok=False)
    with zipfile.ZipFile(archive) as z:
        for name in names:
            p=target/name;p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(z.read(prefix+name))

def load_json(archive,name):
    with zipfile.ZipFile(archive) as z:return json.loads(z.read(name))

def material_rows(db,owners):
    rows=[]
    for _,h,raw in db.execute("SELECT * FROM managed_serial_records_v1"):
        v=json.loads(raw)
        require(_hash(v)==h,"snapshot managed record hash")
        if v.get("contract")!="serial-four-prospective-qualification-v1":continue
        material=v["materials"]
        if {m["id"]:m["artifact_sha256"] for m in material}=={o:owners[o] for o in ("a","b","g","z")}:
            rows.append(material)
    require(len(rows)==1 and len(rows[0])==4,"snapshot unique exact original material rows")
    return rows[0]

def construct(a,root,rows,owners):
    peers={};bytes_by={}
    for m in rows:
        path=root/m["id"]
        if m["kind"]=="graph":
            copy_files(a.source,"serial-admission/"+m["root"]+"/",path,("manifest.json","weights.safetensors"))
            core=GraphNativeCore(path,expected_sha256=m["material_sha256"],count=m["count"])
            core.assert_live();peer=ContextGraphPeer(m["id"],core)
            size=core.resident_weight_bytes()
        else:
            copy_files(a.source,"serial-admission/"+m["root"]+"/",path,
                       ("weights/networks/parity.json","weights/networks/parity.npz","LICENSE"))
            receiver=LoopedParityCore(path,device="cpu")
            bridgepath=root/(m["id"]+"-bridge")
            copy_files(a.source,"serial-admission/"+m["bridge_root"]+"/",bridgepath,("manifest.json","weights.safetensors"))
            bridge=Stitch(bridgepath,expected_sha256=m["bridge_sha256"],receiver=receiver)
            require(receiver.provenance==m["receiver_provenance"],"snapshot original receiver provenance")
            peer=ContextWspPeer(m["id"],receiver,bridge)
            size=receiver.parameter_bytes()+sum(t.numel()*t.element_size() for t in bridge.t.values())
        require(size==m["bytes"] and peer.artifact_sha256==owners[m["id"]],"snapshot original owner material identity")
        peer.ready();peers[peer.id]=peer;bytes_by[peer.id]=size
    for o,archive,prefix,pin in (
        ("learned",a.models,"paired-redundant-archive-a/clone/trained/",FIRST),
        ("learned-second",a.staged,"candidates/clone-214001-trained/",SECOND),
        (NEW_OWNER,a.material,"staged/candidates/227001-trained/",TEMPORAL)):
        path=root/o;copy_files(archive,prefix,path,("manifest.json","weights.safetensors"))
        if o=="learned":
            child=AcquiredVariation(path,expected_sha256=pin,weight_budget_bytes=1048576)
            peer=AcquiredReadoutPeer(o,child)
        elif o=="learned-second":
            child=SecondSkillCandidate(path,expected_sha256=pin,weight_budget_bytes=1048576)
            peer=SecondSkillPeer(o,child,load_json(a.qualification,"report.json"),load_json(a.staged,"sealed.json"),
                                 expected_report_sha256=SECOND_REPORT,expected_seal_sha256=SECOND_SEAL)
        else:
            child=TemporalCandidate(path,expected_sha256=pin)
            peer=TemporalSkillPeer(o,child,load_json(a.topology,"qualified/report.json"),load_json(a.material,"staged/seal.json"))
        peer.ready();require(peer.artifact_sha256==owners[o],"snapshot exact acquired owner identity")
        peers[o]=peer;bytes_by[o]=sum(t.numel()*t.element_size() for t in child.t.values())
    require(len(peers)==7 and sum(bytes_by.values())==991072<=1048576,"snapshot actual seven owned weights")
    all_tensors=[]
    for o,p in peers.items():
        t=p.core._kernel.t if o=="g" else {**p.receiver._torch_tensors(),**{"bridge/"+k:v for k,v in p.bridge.t.items()}} if o in ("a","b","z") else p.child.t
        all_tensors.extend(v.data_ptr() for v in t.values() if v.numel())
    require(len(all_tensors)==len(set(all_tensors)),"snapshot independent tensor storage")
    return peers,bytes_by

def release(peers):
    for o,p in peers.items():
        p.ready()
        if o=="g":p.core.release_weights()
        elif o in ("a","b","z"):p.receiver.release_weights();p.bridge.t.clear()
        else:p.child.t.clear()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in (*PINS,"output"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--material-only",action="store_true",help="verify material residency without inference or held access")
    a=p.parse_args();torch.set_num_threads(2)
    require(all(digest(getattr(a,k))==h for k,h in PINS.items()),"snapshot exact original archive digests")
    with tempfile.TemporaryDirectory(prefix="dev235-seven-") as tmp:
        root=Path(tmp);dbpath=root/"live.sqlite"
        with zipfile.ZipFile(a.revision) as z:dbpath.write_bytes(z.read("live.sqlite"))
        before=digest(dbpath);db=sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)
        try:
            event,old_grant,old_heads,steps,count=snapshot(db,load_json(a.revision,"report.json"))
            rows=material_rows(db,old_grant["owners"])
        finally:db.close()
        owners={**old_grant["owners"],NEW_OWNER:TEMPORAL_PEER}
        heads=expanded_heads(old_heads,old_grant["owners"])
        require(_head_pin(heads)==PROJECTED and _head_pin(old_heads)==HEAD_PIN,"snapshot exact current heads")
        peers,sizes=construct(a,root,rows,owners)
        try:
            result={"contract":"dev235-material-snapshot-v1","status":"COMPLETED","material_pass":True,
                    "owners":owners,"owned_bytes":sizes,"total_owned_bytes":sum(sizes.values()),
                    "source_database_sha256":before,"initial_heads_sha256":PROJECTED,
                    "recomputed_prior_sgd_steps":steps,"prior_episodes_counted":count,
                    "full_application_readback":False,"admission_authorized":False}
            if not a.material_only:
                data={p:load_json(a.cohort,"cohort/"+p+".json") for p in ("practice","held")}
                excluded=load_json(a.cohort,"cohort/excluded.json")
                require(_hash(data)==COHORT,"snapshot exact fresh mixed cohort")
                audit(data,excluded);registry=event["registry"]
                staging=plan(peers,old_heads,registry,[r["payload"] for v in data.values() for r in v],
                             old_owners=old_grant["owners"],old_heads_sha256=HEAD_PIN,
                             episode_budget=BUDGET,weight_budget_bytes=1048576)
                # Repeated frozen technical control: fixed pair from dev230,
                # not selected on dev233 held outcomes.
                old_rows=load_json(a.topology,"cohort/held.json")
                pair=min(r["pair_id"] for r in old_rows if r["pair_id"] is not None)
                cases=[r for r in old_rows if r["pair_id"]==pair]
                fgrant={"contract":FROZEN,"owners":owners,"heads_sha256":PROJECTED,
                        "encoder_sha256":event["impulse_sha256"],"budget":BUDGET,
                        "schedule":{f"repeat-{i}":_hash(r["payload"]) for i,r in enumerate(cases)},
                        "experiment_population_sha256":_hash(["dev235-frozen",owners,PROJECTED]),
                        "learning_authorized":False,"population_episode_authorized":False,"admission_authorized":False}
                frozen=[]
                for i,r in enumerate(cases):
                    d=inspect_groups(peers,heads,registry,r["payload"],episode=f"repeat-{i}",grant=fgrant)
                    assess(d,oracle_for(float(2*r["expected"]-1)))
                    require(not d["self_activated"] and d["actual"]["native_forwards"]==704
                            and all(v["verified"]==(NEW_OWNER in v["members"]) for v in d["attempts"]),
                            "snapshot exact frozen repeated causal control")
                    frozen.append(d)
                grant={"contract":CONTRACT,"scope":"explicit-bounded-material-snapshot-experiment",
                       "source_frozen_report_sha256":_hash(frozen),"prior_checkpoint_sha256":event["prior_checkpoint_sha256"],
                       "revision_sha256":_hash(event),"owners":owners,"initial_heads_sha256":PROJECTED,
                       "encoder_sha256":event["impulse_sha256"],"cohort_sha256":COHORT,
                       "schedule":schedule(data),"budget":BUDGET,"population_episode_authorized":False,
                       "admission_authorized":False}
                report,arms=experiment(peers,heads,registry,data,grant=grant,expected_for=expected)
                result["experiment"]=report;result["staging"]=staging
                result["evidence_sha256"]=_hash({"grant":grant,"frozen":frozen,"arms":arms})
                a.output.mkdir(parents=True,exist_ok=False)
                _write(a.output/"records.json",{"grant":grant,"frozen":frozen,"arms":arms})
            else:a.output.mkdir(parents=True,exist_ok=False)
        finally:release(peers)
        require(digest(dbpath)==before and _head_pin(heads)==PROJECTED,"snapshot unchanged historical source")
        result["source_unchanged"]=True;result["cold_released"]=True
        _write(a.output/"report.json",result);print(json.dumps(result,indent=2))

if __name__=="__main__":main()
