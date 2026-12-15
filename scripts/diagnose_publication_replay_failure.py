"""Diagnostic only: locate the first strict dev596 replay failure, without changing gates."""
import argparse
import hashlib
import json
import os
import platform
import sqlite3
import tempfile
import zipfile
from pathlib import Path

import torch

from audit_native_publication_reception import PINS, audit as original_audit
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import require
from vibeweights.social_publication_replay import audit as publication_replay


def sha(data):
    return hashlib.sha256(data).hexdigest()


def failure(exc):
    result = {"status": "FAIL", "error": str(exc)}
    if str(exc) != "exact replayed publication weight transition":
        return result
    tb = exc.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if (frame.f_code.co_name == "audit"
                and Path(frame.f_code.co_filename).name == "social_publication_replay.py"):
            loc = frame.f_locals
            ep, owner, rev = loc["ep"], loc["o"], loc["rev"] + 1
            stored = loc["heads"].get((owner, rev))
            weights = loc["weights"]
            expected, recorded = loc["expected"], loc["u"]
            fields = {
                k: {"recorded": recorded.get(k), "recomputed": expected.get(k)}
                for k in sorted(recorded.keys() | expected.keys())
                if recorded.get(k) != expected.get(k)
            }
            result.update(episode=ep, owner=owner, revision=rev,
                          receipt_field_differences=fields,
                          stored_transition_present=stored is not None,
                          exact_stored_transition=stored == (ep, loc["prior"], weights, loc["digest"]))
            if stored is not None:
                saved = stored[2]
                result.update(exact_weights=saved == weights,
                              exact_digest=stored[3] == loc["digest"],
                              exact_ancestry=stored[:2] == (ep, loc["prior"]),
                              recorded_weight_count=len(saved),
                              recomputed_weight_count=len(weights))
                if len(saved) == len(weights):
                    errors = [abs(a-b) for a,b in zip(saved, weights, strict=True)]
                    result.update(different_weights=sum(a != b for a,b in zip(saved, weights, strict=True)),
                                  max_absolute_weight_error=max(errors, default=0.0))
            return result
        tb = tb.tb_next
    return result


def compare(path):
    archive, report, cold = PINS[596]
    require(sha(path.read_bytes()) == archive, "exact dev596 archive")
    try:
        strict = original_audit(596, path)
        strict_result = {"status": "PASS", "updates": strict["replay"]["updates"]}
    except ContractError as exc:
        strict_result = failure(exc)
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as td:
        rb, cb = z.read("report.json"), z.read("cold.json")
        require((sha(rb), sha(cb)) == (report, cold), "exact dev596 reports")
        r = json.loads(rb)
        p = Path(td)/"episodes.sqlite"
        p.write_bytes(z.read("episodes.sqlite"))
        with sqlite3.connect(p.as_uri()+"?mode=ro", uri=True) as db:
            require(db.execute("PRAGMA quick_check").fetchall() == [("ok",)], "intact original journal")
            sessions = db.execute("SELECT DISTINCT session FROM social_episodes_v1").fetchall()
            require(len(sessions) == 1, "one original session")
            try:
                replay = publication_replay(db, sessions[0][0], portable_scores=True)
                require(replay["final_heads"] == r["heads_before_held"] and
                        replay["native_calls"] == r["native_calls"] == 32 and
                        replay["updates"] == r["publication_updates"] == 16,
                        "exact original material and counts")
                portable = {"status": "PASS", "scope": "chronological material replay only",
                            "score_differences": replay["score_differences"],
                            "exact_feature_and_weight_replay": replay["exact_feature_and_weight_replay"],
                            "decision_signs_preserved": replay["decision_signs_preserved"],
                            "updates": replay["updates"]}
            except ContractError as exc:
                portable = failure(exc)
    return {"archive_sha256": archive, "report_sha256": report, "cold_sha256": cold,
            "strict_original_audit": strict_result, "separate_portable_replay": portable,
            "original_gate_changed": False, "native_regeneration": False, "admission": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cpu = Path("/proc/cpuinfo")
    model = next((line.split(":",1)[1].strip() for line in cpu.read_text().splitlines()
                  if line.startswith("model name")), None) if cpu.exists() else None
    data = {"contract": "dev625-publication-failure-localization-v1",
            "environment": {"python": platform.python_version(), "torch": torch.__version__,
                            "platform": platform.platform(), "cpu_model": model,
                            "cpu_capability": torch.backends.cpu.get_cpu_capability(),
                            "threads": torch.get_num_threads(),
                            "env": {k: os.environ.get(k) for k in (
                                "OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS",
                                "ATEN_CPU_CAPABILITY","ONEDNN_MAX_CPU_ISA","DNNL_MAX_CPU_ISA")}},
            "result": compare(args.archive)}
    args.output.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(data["result"], sort_keys=True))
    if data["result"]["separate_portable_replay"]["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
