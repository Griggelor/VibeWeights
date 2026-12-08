"""Frozen actual dev229 candidates on preregistered dev230 topology cohort."""
import argparse,json,zipfile
from collections import defaultdict
from pathlib import Path
import torch
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require
from vibeweights.serial_temporal_readout import TemporalCandidate,SEEDS,MODES
from vibeweights.serial_shortest_skill import checker
from probe_graph_serial_independent_topology import audit

ARCHIVE="00e26f8cd5ff1d64685b9fb4db747bc9d5d3d6142f37cbd9405485c890f7a409"
SEAL="c79d6d3cd7c664e6b1f9ace7a547f785cf81ca0230b7de1d876af18041455eff"
SELECTED="227001-trained"
SELECTED_PIN="e0ad9593ed01c55caf30873b594a73b0876c99c10a9c2ba9d3d92b08a2c43470"
ROWS="8ef85b1827b4a7436f6623f1a003ff33d4cfce55a51cc145a41e97780632a68f"
EXCLUDED="1d0062d86effbe4e941e095326765960faab84cc13123e357365555b859c4940"

def measure(source,cohort,out):
    require(digest(source)==ARCHIVE,"dev230 actual local candidate archive")
    rows=json.loads((cohort/"held.json").read_text())
    excluded=json.loads((cohort/"excluded.json").read_text())
    pins=json.loads((cohort/"pins.json").read_text())
    require(_hash(rows)==ROWS==pins["rows_sha256"] and _hash(excluded)==EXCLUDED==pins["excluded_sha256"]
            and pins["learning_authorized"] is False and pins["admission_authorized"] is False,
            "dev230 exact sealed independent cohort")
    audit(rows,excluded)
    out.mkdir(parents=True,exist_ok=False)
    results={}
    with zipfile.ZipFile(source) as z:
        seal=json.loads(z.read("staged/seal.json"));cs=seal["candidates"]
        require(_hash(seal)==SEAL and seal["selected"]==SELECTED and cs[SELECTED]["sha256"]==SELECTED_PIN
                and set(cs)=={f"{s}-{m}" for s in SEEDS for m in MODES},"dev230 original seal")
        for name,c in sorted(cs.items()):
            path=out/"candidates"/name;path.mkdir(parents=True)
            for f in ("manifest.json","weights.safetensors"):
                (path/f).write_bytes(z.read("staged/candidates/"+name+"/"+f))
            child=TemporalCandidate(path,expected_sha256=c["sha256"])
            require(child.m["fit"]==c["fit"] and child.m["mode"]==c["mode"] and child.m["seed"]==c["seed"],
                    "dev230 exact sealed child")
            before=child.pin
            # Maximum batch bound is128: fixed chunks of64, no outcome-based selection.
            raw=[r["payload"][1:] for r in rows];pred=[];scores=[];calls=0
            for i in range(0,len(raw),64):
                v=child.evaluate_raw(raw[i:i+64])
                pred.extend(v["predictions"]);scores.extend(v["scores"]);calls+=v["native_batch_forwards"]
            child.assert_live();require(child.pin==before and len(pred)==158 and calls==33,"dev230 frozen exact coverage")
            family=defaultdict(lambda:{"correct":0,"cases":0});distance=defaultdict(lambda:{"correct":0,"cases":0})
            pairs=defaultdict(list);correct=[];unreachable=[]
            for row,y in zip(rows,pred):
                ok=checker(row["payload"],y);correct.append(ok)
                for d,k in ((family,row["family"]),(distance,str(row["distance"]))):
                    d[k]["correct"]+=int(ok);d[k]["cases"]+=1
                if row["pair_id"] is None:unreachable.append(ok)
                else:pairs[row["pair_id"]].append(ok)
            require(len(pairs)==67 and len(unreachable)==24,"dev230 exact controls")
            results[name]={"correct":sum(correct),"cases":158,"pairs_correct":sum(all(v) for v in pairs.values()),
                           "unreachable_correct":sum(unreachable),"by_family":dict(family),"by_distance":dict(distance),
                           "predictions":pred,"scores":scores,"native_batch_forwards":calls,"candidate_sha256":c["sha256"]}
            child.t.clear()
    s=results[SELECTED];control=[results[f"227001-{m}"] for m in ("initial","reversed","terminal")]
    gates={"selected_all_cases":s["correct"]==158,"selected_all_pairs":s["pairs_correct"]==67,
           "selected_unreachable":s["unreachable_correct"]==24,
           "selected_both_families":all(v["correct"]==v["cases"] for v in s["by_family"].values()),
           "beats_same_seed_controls":all(s["correct"]>v["correct"] for v in control),
           "terminal_no_complete_pairs":all(v["pairs_correct"]==0 for k,v in results.items() if k.endswith("-terminal"))}
    report={"contract":"dev230-frozen-independent-topology-qualification-v1","status":"COMPLETED","measurement_pass":True,
            "qualification_pass":all(gates.values()),"scientific":gates,"selected":SELECTED,"selected_sha256":SELECTED_PIN,
            "seal_sha256":SEAL,"cohort_sha256":ROWS,"cases":158,"results":results,
            "native_batch_forwards":sum(v["native_batch_forwards"] for v in results.values()),
            "training_in_qualification":False,"parent_material_accessed":False,"full_application_readback":False,
            "admission_authorized":False}
    _write(out/"report.json",report);return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("source","cohort","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    result=measure(a.source,a.cohort,a.output)
    print(json.dumps({k:v for k,v in result.items() if k!="results"},indent=2))
