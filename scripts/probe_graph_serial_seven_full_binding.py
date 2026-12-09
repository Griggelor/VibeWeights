"""Bind exact dev235 evidence to the fully restored historical application.

Regression on the already spent cohort, not new independent science.
Repeat the exact experiment scope and all native outputs in the full
application dependency environment. No official admission or runtime grant.
"""
import json,zipfile
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_seven_frozen_diagnostic import BUDGET,CONTRACT as FROZEN,inspect_groups
from vibeweights.serial_seven_social_experiment import experiment,oracle_for
from vibeweights.serial_frozen_shortest_baseline import assess
from probe_graph_serial_seven_assimilation_cohort import expected
from probe_graph_serial_seven_material_snapshot import COHORT,PROJECTED,load_json,PINS
from probe_graph_serial_seven_admission_staging import ARCHIVE,FINAL,REPORT,RECORDS,REPLAY,plan
from probe_graph_serial_seven_frozen_readback import measure
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_six_continuation import main
from probe_graph_serial_selection_readback import require

CONTRACT="dev236-full-application-material-binding-v1"
STAGING_ZIP="dba5a0c0acec0e17f3e384438e727fdd4a92033d19e3485acf5b442061430e37"
STAGING_REPORT="1577824f7ca7d141d613be8a9880c4bf147449f94a18df6ebf68e0643313b580"
PROPOSAL="c7adef61e91d512a9d99413d462f16a7bd27145f3b71105b014b38f85067c737"

def bind(a,prior,view,peers,heads,frozen_full,evidence_full):
    require(digest(a.dev235_evidence_zip)==ARCHIVE and digest(a.dev236_staging_zip)==STAGING_ZIP
            and digest(a.seven_cohort_zip)==PINS["cohort"],
            "full binding exact original measurement and proposal archives")
    with zipfile.ZipFile(a.dev235_evidence_zip) as z:
        old=json.loads(z.read("actual/report.json"));records=json.loads(z.read("actual/records.json"))
        replay=json.loads(z.read("replay/report.json"))
    with zipfile.ZipFile(a.dev236_staging_zip) as z:
        proposal=json.loads(z.read("actual/proposal.json"));staging=json.loads(z.read("actual/report.json"))
    require(_hash(old)==REPORT and _hash(records)==RECORDS and _hash(replay)==REPLAY
            and _hash(proposal)==PROPOSAL==staging["proposal_sha256"] and _hash(staging)==STAGING_REPORT
            and staging["measurement_pass"] and all(staging["gates"].values())
            and not staging["admission_authorized"],"full binding exact staged evidence")
    require(frozen_full["full_application_readback"] and frozen_full["measurement_pass"]
            and all(frozen_full["gates"].values()) and _hash(evidence_full)==frozen_full["records_sha256"]
            and _head_pin(heads)==PROJECTED and proposal["source_revision_sha256"]==view.pin,
            "full binding actual historical restoration prerequisite")
    data={p:load_json(a.seven_cohort_zip,"cohort/"+p+".json") for p in ("practice","held")}
    excluded=load_json(a.seven_cohort_zip,"cohort/excluded.json")
    require(_hash(data)==COHORT,"full binding exact spent regression cohort")
    # Recompute the cold proposal against the actual restored database, not
    # a new snapshot used in place of the historical application.
    revision=json.loads((a.actual_revision/"report.json").read_text())
    rebuilt=plan(view.live.db,revision,old,records,replay,data,excluded)
    require(rebuilt==proposal,"full binding exact proposal in restored historical view")
    registry=view.event["registry"];owners={o:p.artifact_sha256 for o,p in sorted(peers.items())}
    require(owners==old["owners"]==records["grant"]["owners"] and all(p.ready() is None for p in peers.values()),
            "full binding exact resident materials")
    rows=load_json(a.topology_evidence_zip,"cohort/held.json")
    pair=min(r["pair_id"] for r in rows if r["pair_id"] is not None)
    cases=[r for r in rows if r["pair_id"]==pair]
    fgrant={"contract":FROZEN,"owners":owners,"heads_sha256":PROJECTED,
            "encoder_sha256":view.event["impulse_sha256"],"budget":BUDGET,
            "schedule":{f"repeat-{i}":_hash(r["payload"]) for i,r in enumerate(cases)},
            "experiment_population_sha256":_hash(["dev235-frozen",owners,PROJECTED]),
            "learning_authorized":False,"population_episode_authorized":False,"admission_authorized":False}
    frozen=[]
    for i,r in enumerate(cases):
        d=inspect_groups(peers,heads,registry,r["payload"],episode=f"repeat-{i}",grant=fgrant)
        frozen.append(assess(d,oracle_for(float(2*r["expected"]-1))))
    grant=records["grant"]
    require(grant["source_frozen_report_sha256"]==_hash(records["frozen"])
            and grant["revision_sha256"]==view.pin
            and grant["prior_checkpoint_sha256"]==view.event["prior_checkpoint_sha256"],
            "full binding exact measured grant")
    result,arms=experiment(peers,heads,registry,data,grant=grant,expected_for=expected)
    # A different result is a measured negative binding, not permission to
    # alter tolerances, choose a different seed or import another head.
    gates={"exact_frozen_native_records":frozen==records["frozen"],
           "exact_experiment_summary":result==old["experiment"],
           "exact_plastic_chain":arms["plastic"]==records["arms"]["plastic"],
           "exact_frozen_chain":arms["frozen"]==records["arms"]["frozen"],
           "exact_final_heads":arms["plastic"]["final_heads_sha256"]==FINAL,
           "scientific_retention":result["assimilation_pass"] is True,
           "initial_heads_unchanged":_head_pin(heads)==PROJECTED}
    actual={"grant":grant,"frozen":frozen,"arms":arms}
    report={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
            "full_application_readback":True,"binding_pass":all(gates.values()),"gates":gates,
            "original_report_sha256":REPORT,"original_records_sha256":RECORDS,
            "proposal_sha256":PROPOSAL,"projected_population_sha256":proposal["projected_population_sha256"],
            "actual_records_sha256":_hash(actual),"actual_experiment":result,
            "historical_frozen_readback_sha256":_hash(frozen_full),
            "actual_experiment_episodes":512,"actual_population_episodes":0,
            "admission_authorized":False,"native_execution_authorized":False}
    return report,{"historical_frozen":frozen_full,"historical_records":evidence_full,"native_regression":actual}

if __name__=="__main__":
    main(readback=lambda a,p,d:restore_readback(a,p,d,
         after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,
         after=lambda a,p,v,o,d,b:measure(a,p,v,o,d,b,after=bind))))
