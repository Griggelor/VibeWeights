"""Prospective synthetic-only grant and frozen development selection, separate from ESA2n."""
from .esa_fresh_scope_protocol import manifest,validate_manifest,TASKS
from .esa_public_cohort import pin
CONTRACT="esa2o-stable-adam-v1"
ARMS={"original":.02,"reduced":.00125}

def protocol(task):
    m=manifest(task)
    return dict(contract=CONTRACT,prepared_manifest=m,prepared_sha256=m["sha256"],
        grant=dict(synthetic_only=True,fit=True,material_export=True,pool=False,production=False),
        arms=dict(ARMS),steps=16,rank=4,cap=.03,
        selection="max development controls, then acquisition, then prefer reduced on exact tie",
        held_selected_once=True,calibration_used=False)

def validate(p,task):
    if p!=protocol(task):raise ValueError("exact new prospective research grant")
    return validate_manifest(p["prepared_manifest"],task)

def choose(rows,results):
    if set(results)!=set(ARMS) or len(rows)!=4:raise ValueError("complete development arms")
    scores={}
    for arm,values in results.items():
        if [v["id"] for v in values]!=[r["id"] for r in rows]:raise ValueError("exact development row identities")
        scores[arm]=(sum(v["assessment"]["verified"] for r,v in zip(rows,values) if r["kind"]!="acquisition"),
                     sum(v["assessment"]["verified"] for r,v in zip(rows,values) if r["kind"]=="acquisition"))
    return max(ARMS,key=lambda k:(scores[k],k=="reduced"))
