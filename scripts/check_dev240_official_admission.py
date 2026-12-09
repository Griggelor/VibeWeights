"""Read-only check of the actual dev240 admission and every prior receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3

from vibeweights.serial_seven_admission import guard, bases, STAGING_GUARD, HEADS, CURRENT, TABLE
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights import social_revisions as revisions
from vibeweights.qwen3_fragments import _hash, _write
from vibeweights.social_serial import require

SOURCE = "77518e980748096de883cdc66323979c4200023baf97b9663e1c0dcb5273eb82"
REPORT = "979002742469ee52b138482b3c8fe33a2b9d70f1a44601362c6d1e705ff3a778"
PLAN = "8738b11dc13c34c363d45a2ab8e577bb782cd1c858a8469b910f438bf8fdc9d0"
EVENT = "5685654b80707cd0826eee2ba0f18df53416a84152cc379f6424193e4989b05b"


def check(source, measured, planned):
    target = measured / "admitted.sqlite"
    event = json.loads((measured / "traces.json").read_text())["event"]
    report = json.loads((measured / "report.json").read_text())
    plan = json.loads((planned / "report.json").read_text())
    require(_hash(report) == REPORT and _hash(plan) == PLAN and _hash(event) == EVENT
            == report["event_sha256"] == plan["event_sha256"], "dev240 exact plan and completed measurement")
    require(report["admission_pass"] and all(report["gates"].values()), "dev240 actual positive admission")
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    require(source_sha == SOURCE and hashlib.sha256(target.read_bytes()).hexdigest()
            == report["admitted_database_sha256"], "dev240 exact original and admitted databases")
    old = sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    new = sqlite3.connect(target.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        require(guard(old) == guard(new, event=event) == STAGING_GUARD, "dev240 entire prior source guard")
        chain = revisions.history(new, event["session"])
        before = revisions.history(old, event["session"])
        require(chain[:-1] == before and chain[-1] == (event["spec"], CURRENT) and len(chain) == 5,
                "dev240 exact old revision ancestry")
        query = "SELECT rowid,* FROM social_episodes_v1 ORDER BY rowid"
        require(old.execute(query).fetchall() == new.execute(query).fetchall(), "dev240 every prior receipt row unchanged")
        rows = new.execute("SELECT session,episode,receipt,receipt_sha FROM social_episodes_v1 ORDER BY rowid").fetchall()
        require(len(rows) == 1586 and all(_hash(json.loads(receipt)) == sha for _, _, receipt, sha in rows)
                and sum(x[0] == event["session"] for x in rows) == 1346, "dev240 recomputed all receipt hashes")
        require(new.execute("PRAGMA quick_check").fetchall() == [("ok",)], "dev240 SQLite integrity")
        require(_head_pin(bases(event["proposal"])) == HEADS, "dev240 all imported head identities")
        require(new.execute("SELECT session,event,sha FROM " + TABLE).fetchall() ==
                [(event["session"], json.dumps(event, sort_keys=True, separators=(",", ":"), allow_nan=False), EVENT)],
                "dev240 exact committed event")
    finally:
        old.close()
        new.close()
    return {"contract": "dev240-postcommit-readonly-check-v1", "status": "COMPLETED", "all_checks_pass": True,
            "report_sha256": REPORT, "event_sha256": EVENT, "plan_report_sha256": PLAN,
            "source_database_sha256": source_sha, "admitted_database_sha256": report["admitted_database_sha256"],
            "all_prior_receipts_count": len(rows), "same_session_count": 1346,
            "all_prior_receipt_hashes_recomputed": True, "all_prior_receipt_rows_equal": True,
            "old_revision_chain_exact": True, "revision_chain_length": len(chain), "other_sessions_unchanged": True,
            "sqlite_quick_check": "ok", "exact_source_guard": STAGING_GUARD, "heads_sha256": HEADS,
            "native_population_episodes": 0}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "measured", "planned", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    result = check(a.source, a.measured, a.planned)
    _write(a.output, result)
    print(json.dumps(result, indent=2))
