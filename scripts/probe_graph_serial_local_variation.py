"""Actual local variation staging from four measured reactivated checkpoints."""
import argparse,json
from pathlib import Path
from unittest.mock import patch
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.factory import digest
from vibeweights.serial_local_variation import plan_variation,stage_variation,MIN_EXPERIENCE
from vibeweights import serial_local_variation as variation
from vibeweights import managed_serial_application as managed
from probe_graph_serial_selection_readback import SOURCE_DATA,SOURCE_RECORDS,dbpin,refusal,require
from probe_graph_serial_reactivation_restore import AUTH

DATA="a8083b2d1715074f11cbc110a18cb4cf498a13cfd521cd169514213fe08847a4"
RECORDS="4b80d7ed70424f606deda9c2f2f7ebcea3193c3afd050ac8712b94a5ca8e55d4"
PINS={"paired-redundant":{"a":"37f979aa3d9a1dc6b5fb3607bd385c2f490690d208f182d54cc1d68442795724",
                          "b":"26ecbffdabca3bf0acb9ca45fa5027e4bd52fbb2f3aba069261bf0b0ed36a5e3"},
      "swapped-redundant":{"a":"488050a354f38fafe106860ea021da0e35e2b76f293f25d206e17af8c9a67aa2",
                           "b":"ff8f611a546a3777de1bf0a7ee563876cb16bc348f0728ce5943f0873bee8a38"}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","restored","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    material=(a.source/"serial-admission").resolve()
    def load(path):return json.loads(path.read_text())
    require(_hash(load(a.source/"serial-new-owner"/"fixtures.json"))==SOURCE_DATA
        and _hash(load(a.source/"serial-new-owner"/"records.json"))==SOURCE_RECORDS
        and _hash(load(a.restored/"fixtures.json"))==DATA and _hash(load(a.restored/"records.json"))==RECORDS,
        "variation exact actual upstream artifact")
    report=load(a.restored/"report.json");require(report["reactivated_restore_pass"] and report["records_sha256"]==RECORDS,
        "variation actual lifecycle PASS")
    results={};gates={}
    for session,owners in PINS.items():
        for owner,pin in owners.items():
            key=f"{session}-archive-{owner}";print("variation",key,flush=True)
            require(report["results"][key]["checkpoint"]==pin,"variation exact checkpoint")
            host=Cooperation(a.restored/f"{key}.sqlite")
            try:
                before=dbpin(host)
                def plan(**kw):return plan_variation(host,session,pin,authorization_sha256=AUTH[key],seed=194101,**kw)
                with patch.object(managed,"GraphNativeCore",side_effect=AssertionError("unexpected graph construction")),patch.object(managed,"LoopedParityCore",side_effect=AssertionError("unexpected receiver construction")),patch.object(managed,"Stitch",side_effect=AssertionError("unexpected bridge construction")):
                    pl=plan();zero=plan(max_births=0)
                    require(len(pl["requests"])==len(pl["chosen"])==1,"variation actual local request")
                    req=pl["requests"][0];chosen=pl["chosen"][0]
                    require(req["id"]==chosen and len(req["experience"])>=MIN_EXPERIENCE,"variation actual own evidence")
                    parent=material/req["parent"]["root"]/"weights.safetensors";parentpin=digest(parent)
                    cap=2*req["required_candidate_bytes"]
                    out=root/key
                    opts={"material_root":material,"source_weight_cap":692980,"candidate_weight_cap":cap}
                    def run(p=pl,id=chosen,path=out,**kw):
                        return stage_variation(host,p,id,path,**{**opts,**kw})
                    with patch.object(variation,"load_file",side_effect=AssertionError("tensor allocation before preflight")):
                        cg={"deterministic_request":plan()==pl,"zero_birth_control":zero["requests"]==pl["requests"] and not zero["chosen"],
                            "unchosen_refused":refusal(lambda:run(p=zero),"stale or unchosen request"),
                            "forged_request_refused":refusal(lambda:run(id="forged"),"stale or unchosen request"),
                            "candidate_cap_refused":refusal(lambda:run(candidate_weight_cap=cap-1),"candidate byte cap"),
                            "source_cap_refused":refusal(lambda:run(source_weight_cap=692979),"full material cap"),
                            "wrong_authority_refused":refusal(lambda:plan_variation(host,session,pin,authorization_sha256="0"*64,seed=194101),"checkpoint/authority"),
                            "stale_checkpoint_refused":refusal(lambda:plan_variation(host,session,report["results"][key]["prior_checkpoint"],authorization_sha256=AUTH[key],seed=194101),"stale checkpoint")}
                    require(not out.exists() and dbpin(host)==before,"variation preflight no writes")
                    q=run();second=root/f"{key}-repeat";rep=run(path=second)
                    cg["deterministic_material"]=q==rep and all(
                        digest(out/m/"weights.safetensors")==digest(second/m/"weights.safetensors") for m in ("clone","mutation"))
                    cg["exact_clone"]=q["material"]["clone"]["changed_elements"]==0
                    cg["actual_mutation"]=q["material"]["mutation"]["weights_sha256"]!=parentpin and q["material"]["mutation"]["changed_elements"]>0
                    cg["candidate_budget"]=q["candidate_owned_bytes"]==cap==198440
                    cg["parent_and_source_immutable"]=digest(parent)==parentpin and dbpin(host)==before
                    cg["no_native_construction_or_admission"]=not q["admitted"] and not q["competence_claim"]
                    cg["overwrite_refused"]=refusal(run,"output exists")
                    _write(out/"plan.json",pl)
                    import shutil
                    shutil.rmtree(second)
                results[key]={"request_id":chosen,"plan_sha256":_hash(pl),"experience_count":len(req["experience"]),
                    "parent_material_sha256":req["parent"]["material_sha256"],"report":q}
                gates[key]=cg
            finally:host.close()
    out={"status":"COMPLETED","contract":"serial-local-variation-probe-v1","sources":4,"staged_mutations":4,"clone_controls":4,
        "new_native_episodes":0,"results":results,"gates":gates,"variation_pass":all(all(g.values()) for g in gates.values()),
        "scope":"local actual historical experience and independent material variation only, no acquired competence or live admission"}
    _write(root/"report.json",out);print(json.dumps(out,indent=2))


if __name__=="__main__":main()
