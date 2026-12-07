"""New diagnostic-only cohort, separate from all acquisition and held data."""
import argparse,json,random
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_shortest_ingress import COHORT_SHA256,TEACHER_SHA256
from probe_graph_serial_shortest_skill import (audit,exclusion,generate_pairs,generate_controls)
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require

CONTRACT="shortest-frozen-baseline-cohort-v1"
HELD_PIN="381f2fe27f14ead175c13e14249ecdc7ed787cdad7e7dbc1741beee19164ec1d"

def baseline_exclusions(second,mixed,prior,shortest):
    excluded,_=exclusion(second,mixed,prior)
    original=load(shortest,"excluded.json")
    data={phase:load(shortest,phase+".json") for phase in ("teacher","held")}
    pins=load(shortest,"pins.json")
    require(original==excluded and _hash(original)==pins["excluded_sha256"]
            and pins["data_sha256"]==_hash(data)==COHORT_SHA256
            and pins["teacher_sha256"]==_hash(data["teacher"])==TEACHER_SHA256
            and pins["held_sha256"]==_hash(data["held"])==HELD_PIN
            and pins["status"]=="PREPARED" and pins["native_episodes"]==0,
            "baseline exact original dev221 cohorts")
    # Offline exclusion audit only; neither teacher nor held rows enter the
    # diagnostic output. No model outputs used in generation or selection.
    audit(data,original)
    all_seen=set(original)|{r["structure"] for rows in data.values() for r in rows}
    require(len(all_seen)==8946,"baseline exact prior structural exclusion")
    return sorted(all_seen)

def prepare(second,mixed,prior,shortest):
    excluded=baseline_exclusions(second,mixed,prior,shortest);seen=set(excluded)
    data={phase:generate_pairs(seen,phase,seed_domain="dev224-frozen-baseline-pairs")
          for phase in ("teacher","held")}
    data["held"].extend(generate_controls(seen,seed_domain="dev224-frozen-baseline-unreachable"))
    for phase,seed in (("teacher",224101),("held",224102)):random.Random(seed).shuffle(data[phase])
    audit(data,excluded,expected_exclusions=8946)
    diagnostics=[{**r,"stratum":name} for phase,name in (("teacher","near"),("held","far")) for r in data[phase]]
    random.Random(224103).shuffle(diagnostics)
    require(len(seen)==9002 and len(diagnostics)==104,"baseline exact diagnostic coverage")
    pins={"contract":CONTRACT,"status":"PREPARED","source_cohort_sha256":COHORT_SHA256,
          "excluded_count":8946,"excluded_sha256":_hash(excluded),"new_structures":56,
          "diagnostic_cases":104,"near_cases":48,"far_cases":56,"matched_pairs":48,"unreachable_controls":8,
          "diagnostics_sha256":_hash(diagnostics),"native_episodes":0,
          "training_authorized":False,"admission_authorized":False,"native_execution_authorized":False,
          "competence_deficit_established":False}
    return excluded,diagnostics,pins

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("second","mixed","prior","shortest","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();excluded,diagnostics,pins=prepare(a.second,a.mixed,a.prior,a.shortest)
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",excluded),("diagnostics",diagnostics),("pins",pins)):
        _write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
