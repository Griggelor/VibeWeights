"""Actual full readback experiment candidate; requires original artifacts.

First run dev232 full seven-owner frozen gates, then compare plastic and
frozen natural selection using the same actual seven materials and heads.
No persistent population mutation, no new material fit or admission.
"""
import json,zipfile
from pathlib import Path
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_seven_frozen_diagnostic import BUDGET
from vibeweights.serial_seven_social_experiment import CONTRACT,experiment,schedule
from probe_graph_serial_seven_assimilation_cohort import audit,expected
from probe_graph_serial_seven_frozen_readback import measure,PROJECTED
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_six_continuation import main
from probe_graph_serial_selection_readback import require

COHORT_ZIP="f401302233041a07b66c81b58f022866f6b2ac68db0818dc516fede62ad0252c"
COHORT="f41e03a06f361ecb9c0b9e288f63d153117db416728917b1ce768a3400972e3d"

def learn(a,prior,view,peers,heads,frozen,evidence):
    require(frozen["contract"]=="actual-seven-frozen-readback-v1" and frozen["measurement_pass"]
            and frozen["full_application_readback"] and all(frozen["gates"].values())
            and frozen["records_sha256"]==_hash(evidence)
            and _head_pin(heads)==PROJECTED,"seven actual frozen prerequisite")
    require(digest(a.seven_cohort_zip)==COHORT_ZIP,"seven actual sealed cohort ZIP")
    with zipfile.ZipFile(a.seven_cohort_zip) as z:
        data={p:json.loads(z.read("cohort/"+p+".json")) for p in ("practice","held")}
        excluded=json.loads(z.read("cohort/excluded.json"));pins=json.loads(z.read("cohort/pins.json"))
    root=Path(__file__).resolve().parents[1]
    require(pins==json.loads((root/"evidence/dev233-seven-assimilation-cohort-pins.json").read_text())
            and _hash(data)==COHORT==pins["data_sha256"] and _hash(excluded)==pins["excluded_sha256"]
            and all(_hash(data[p])==pins[p+"_sha256"] for p in data)
            and not pins["learning_authorized"] and not pins["admission_authorized"],
            "seven exact independent practice/held pins")
    audit(data,excluded)
    grant={"contract":CONTRACT,"scope":"explicit-bounded-matched-local-social-learning",
           "source_frozen_report_sha256":_hash(frozen),"prior_checkpoint_sha256":frozen["grant"]["prior_checkpoint_sha256"],
           "revision_sha256":view.pin,"owners":frozen["grant"]["owners"],"initial_heads_sha256":PROJECTED,
           "encoder_sha256":view.event["impulse_sha256"],"cohort_sha256":COHORT,
           "schedule":schedule(data),"budget":BUDGET,"population_episode_authorized":False,
           "admission_authorized":False}
    result,arms=experiment(peers,heads,view.event["registry"],data,grant=grant,expected_for=expected)
    result["full_application_readback"]=True
    result["frozen_prerequisite_sha256"]=_hash(frozen)
    result["evidence_sha256"]=_hash({"frozen":frozen,"records":evidence,"grant":grant,"arms":arms})
    return result,{"frozen":frozen,"records":evidence,"grant":grant,"arms":arms}

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,
         after=lambda a,p,v,o,d,b:measure(a,p,v,o,d,b,after=learn))))
