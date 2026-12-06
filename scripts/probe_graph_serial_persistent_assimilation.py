"""Actual dev203 proof readback for prospective persistent population expansion."""
import argparse
import json
from pathlib import Path

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash, _write
from vibeweights.serial_persistent_assimilation import plan_expansion, TRAINED
from probe_graph_serial_perception_runtime import CURRENT_PINS, AUTH, PER, FULL_CAP
from probe_graph_serial_selection_readback import dbpin, refusal, require
from probe_graph_serial_opportunity import verifier

def load(root, name):
    return json.loads((root / name).read_text())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "opportunities", "request_evidence", "models", "cohorts",
                 "migrated", "comparison", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    comparison = load(a.comparison, "report.json")
    migrated = load(a.migrated, "report.json")
    records = load(a.migrated, "records.json")
    practice = load(a.cohorts, "practice.json")
    held = load(a.cohorts, "held.json")
    evaluation = load(a.request_evidence, "report.json")
    require(comparison["legacy_sha256"] == "551d4c628b38c7efa313987f3e0bd6cfc0a97a4b3babc92a85097c20bd47de5d"
            and comparison["migrated_sha256"] == "9fc422d7a5afb21d7bdc00a3613e81f2ace2b1464b09cece14be0935b17c3bc5"
            and comparison["practice_sha256"] == "0d05f47f17c5f322d70495db10ce824dc403b61b47e3dc377b93ea52e673d557"
            and comparison["held_sha256"] == "bc852d58a542d564e84306f2bd4281d035d2def48b079b2190a8f2dcc3128301",
            "persistent assimilation actual comparison pins")
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    results, gates = {}, {}
    for key, (checkpoint, _) in sorted(CURRENT_PINS.items()):
        source_session = key.rsplit("-archive-", 1)[0]
        source = Cooperation(a.opportunities / f"{key}.sqlite")
        try:
            source_pin = dbpin(source)
            results[key], gates[key] = {}, {}
            for arm in TRAINED:
                print("persistent assimilation preflight", key, arm, flush=True)
                audit = Cooperation(a.migrated / f"{key}-{arm}.sqlite")
                try:
                    audit_pin = dbpin(audit)
                    opts = dict(authorization_sha256=AUTH[key], source_key=key, arm=arm,
                                audit_session="assimilation203", comparison=comparison,
                                comparison_sha256=_hash(comparison), migrated=migrated,
                                records=records, practice=practice, held=held, evaluation=evaluation,
                                execution=load(a.models/key, "request-execution.json"),
                                material_root=(a.source/"serial-admission").resolve(),
                                child_root=a.models/key/arm.split("-")[0]/"trained",
                                weight_budget_bytes=FULL_CAP, episode_budget=PER,
                                verifier=lambda row, value: verifier(row)(value))
                    def read(**changes):
                        return plan_expansion(source, audit, source_session, checkpoint, **{**opts, **changes})
                    plan = read()
                    require(plan["projected_owned_bytes"] == 792212 and plan["audit"]["episodes"] == 208
                            and len(plan["audit"]["new_owner_heads"]) == 5,
                            "persistent assimilation exact planned topology")
                    gates[key][arm] = {"exact_plan": plan == read(),
                        "wrong_comparison_refused": refusal(lambda: read(comparison_sha256="0"*64), "positive matched evidence"),
                        "cap_refused": refusal(lambda: read(weight_budget_bytes=792211), "projected full weight cap"),
                        "wrong_verifier_refused": refusal(lambda: read(verifier=lambda row, value: (False, 0.)),
                                                          "independent held assessment"),
                        "no_authority": not plan["admission_authorized"] and not plan["runtime_changed"] and plan["native_allocations"] == 0,
                        "source_audit_immutable": dbpin(source) == source_pin and dbpin(audit) == audit_pin}
                    _write(out/f"{key}-{arm}-plan.json", plan)
                    results[key][arm] = {"sha256": _hash(plan), "audit": plan["audit"],
                                         "owned_bytes": plan["projected_owned_bytes"]}
                finally:
                    audit.close()
        finally:
            source.close()
    report = {"contract": "serial-persistent-assimilation-preflight-probe-v1", "status": "COMPLETED",
              "sources": 4, "arms": 2, "readback_episodes": 4*2*208, "new_native_episodes": 0,
              "comparison_sha256": _hash(comparison), "results": results, "gates": gates,
              "preflight_pass": all(all(all(g.values()) for g in arms.values()) for arms in gates.values()),
              "admitted": False}
    _write(out/"report.json", report)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
