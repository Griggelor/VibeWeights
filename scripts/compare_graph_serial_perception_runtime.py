"""Compare exact same-cohort legacy and migrated native evidence."""
import argparse,json
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.social_serial import require


def compare(legacy,migrated):
    require(legacy["mode"]=="legacy" and migrated["mode"]=="migrated"
        and all(r["measurement_pass"] and not r["admitted"] for r in (legacy,migrated))
        and all(legacy[k]==migrated[k] for k in ("prior","practice_sha256","held_sha256","sources","arms","episodes","source_snapshots","migration_pins")),
        "perception matched independent evidence")
    rows={};gates={}
    for key in legacy["results"]:
        rows[key]={};gates[key]={}
        for arm in ("clone-trained","mutation-trained"):
            before=legacy["results"][key]["arms"][arm]["families"];after=migrated["results"][key]["arms"][arm]["families"]
            b=legacy["results"][key]["arms"][arm]["held_work"];a=migrated["results"][key]["arms"][arm]["held_work"]
            rows[key][arm]={"legacy":before,"migrated":after,"legacy_held_work":b,"migrated_held_work":a,
                "saved_owner_steps":b["owner_steps"]-a["owner_steps"],"saved_subsets":b["subsets"]-a["subsets"],
                "saved_native_forwards":b["native_forwards"]-a["native_forwards"]}
            gates[key][arm]={"retention":all(after[k]["correct"]>=before[k]["correct"] for k in ("21","22","23","opaque")),
                "colliding_old_context_membership_reduced":after["22"]["learned_membership"]<before["22"]["learned_membership"],
                "owner_steps_reduced":a["owner_steps"]<b["owner_steps"],
                "no_native_work_regression":a["native_forwards"]<=b["native_forwards"]}
    return {"contract":"serial-perception-runtime-matched-v1","status":"COMPLETED","legacy_sha256":_hash(legacy),
        "migrated_sha256":_hash(migrated),"episodes":legacy["episodes"]+migrated["episodes"],"prior":legacy["prior"],
        "practice_sha256":legacy["practice_sha256"],"held_sha256":legacy["held_sha256"],
        "results":rows,"gates":gates,"measurement_pass":True,
        "perception_runtime_pass":legacy["assimilation_pass"] and migrated["assimilation_pass"]
            and all(all(all(g.values()) for g in arms.values()) for arms in gates.values()),"admitted":False}


def main():
    p=argparse.ArgumentParser()
    for k in ("legacy","migrated","output"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args()
    reports=[]
    for root in (a.legacy,a.migrated):
        r=json.loads((root/"report.json").read_text());rec=json.loads((root/"records.json").read_text())
        require(r["records_sha256"]==_hash(rec) and len(rec)==4 and all(len(v)==7 and all(len(x)==56 for x in v.values()) for v in rec.values()),
            "perception matched records")
        reports.append(r)
    result=compare(*reports);a.output.mkdir(parents=True,exist_ok=False)
    _write(a.output/"report.json",result);print(json.dumps(result,indent=2))


if __name__=="__main__":main()
