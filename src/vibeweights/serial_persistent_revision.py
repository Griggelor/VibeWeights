"""Bounded atomic four-to-five population revision; no executable runtime yet.

The source is an exclusive idle trusted Cooperation store. Admission binds the
independently verified dev204 preflight and an explicit host grant. Original
source rows stay byte-identical; actual newcomer head ancestry is retained
in proof, never fabricated as source-session SGD history.
"""
import hashlib
import json
import sqlite3
from pathlib import Path

from .abi import ContractError
from .qwen3_fragments import _hash, _hex
from .managed_serial_application import _idle, _weight_cap, IMPULSE
from .serial_persistent_assimilation import plan_expansion, CONTRACT as PREFLIGHT, TRAINED
from .serial_perception_runtime import validate_projection
from .social_revisions import history, historical, _decode, PERSISTENT_TABLE, PERSISTENT_POLICY
from .social_serial import ASSIMILATION_POLICY, FOUR_POLICY, normalize_budget, require

CONTRACT = "serial-four-to-five-persistent-revision-v1"
GRANT = "serial-persistent-expansion-host-grant-v1"
MAX_PROOF = 256 * 1024
MAX_ROWS = 100000
MAX_BYTES = 256 * 1024 * 1024


def _raw(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def target_spec(plan):
    qualified = plan["qualified_population"]
    require(qualified["credit_policy"] == ASSIMILATION_POLICY
            and qualified["width"] == 32 and qualified["output_width"] == 1
            and len(qualified["cores"]) == 5, "persistent revision qualified topology")
    return {**qualified, "credit_policy": PERSISTENT_POLICY}


def _shape(previous, current):
    return (previous.get("credit_policy") == FOUR_POLICY
            and current.get("credit_policy") == PERSISTENT_POLICY
            and previous.get("impulse_source_sha256") == IMPULSE
            and current.get("impulse_source_sha256") != IMPULSE
            and previous.get("width") == current.get("width") == 32
            and previous.get("output_width") == current.get("output_width") == 1
            and len(previous["cores"]) == 4 and len(current["cores"]) == 5
            and set(current["cores"]) - set(previous["cores"]) == {"learned"}
            and all(current["cores"].get(k) == v for k, v in previous["cores"].items())
            and {k: v for k, v in previous.items() if k not in ("cores", "credit_policy", "impulse_source_sha256")}
            == {k: v for k, v in current.items() if k not in ("cores", "credit_policy", "impulse_source_sha256")})


def grant_for(plan, *, authority_sha256, verifier_sha256):
    """Explicit trusted-host grant template; hashes are pins, not signatures."""
    _hex(authority_sha256)
    _hex(verifier_sha256)
    require(plan["contract"] == PREFLIGHT and not plan["admission_authorized"],
            "persistent revision read-only preflight")
    return {"contract": GRANT, "session": plan["source_session"], "plan_sha256": _hash(plan),
            "source_checkpoint": plan["source_checkpoint"], "previous": plan["source_population_sha256"],
            "current": _hash(target_spec(plan)), "authority_sha256": authority_sha256,
            "verifier_sha256": verifier_sha256, "weight_budget_bytes": plan["weight_budget_bytes"],
            "episode_budget": plan["episode_budget"], "authorize_revision": True,
            "authorize_execution": False}


def _validate(plan, grant, grant_pin, previous, current, session):
    require(type(plan) is dict and plan["contract"] == PREFLIGHT
            and plan["source_session"] == session and plan["source_population_sha256"] == _hash(previous)
            and plan["source_boundary"]["population_sha256"] == _hash(previous)
            and plan["arm"] in TRAINED and plan["native_allocations"] == 0
            and plan["runtime_changed"] is False and plan["admission_authorized"] is False
            and _shape(previous, current) and target_spec(plan) == current
            and plan["qualified_population_sha256"] == _hash(plan["qualified_population"]),
            "persistent revision exact source/target plan")
    _hex(grant_pin)
    require(_hash(grant) == grant_pin and grant == grant_for(plan,
            authority_sha256=grant["authority_sha256"], verifier_sha256=grant["verifier_sha256"]),
            "persistent revision explicit host grant")
    require(plan["source_snapshot"]["owners"] == previous["cores"]
            and plan["source_snapshot"]["boundary"] == plan["source_boundary"]
            and plan["source_snapshot"]["checkpoint"] == plan["source_checkpoint"],
            "persistent revision source snapshot binding")
    validate_projection(plan["source_snapshot"], plan["snapshot_sha256"], plan["migration"], plan["migration_sha256"])
    require(current["impulse_source_sha256"] == plan["migration"]["new_impulse_sha256"]
            and current["cores"]["learned"] == _hash(["serial-acquired-readout-peer-v1", "learned", plan["child"]["sha256"]])
            and plan["projected_owned_bytes"] == sum(r["bytes"] for r in plan["source_materials"]) + plan["child"]["bytes"]
            and plan["projected_owned_bytes"] <= _weight_cap(grant["weight_budget_bytes"]),
            "persistent revision exact material and ABI cap")
    normalize_budget(grant["episode_budget"])


def _quote(name):
    return '"' + name.replace('"', '""') + '"'


def _source_guard(db, session, *, prefix_limits=None, continuation_tables=()):
    """Digest every existing table and row except the three transition writes.

    Existing revision rows and all other sessions remain protected. The
    current revision-head row is validated separately by history(). This is a
    frozen-source guard, not a future live checkpoint with appended episodes.
    """
    h = hashlib.sha256()
    count = size = 0

    def add(value):
        nonlocal size
        raw = _raw(value).encode("utf-8")
        size += len(raw)
        require(size <= MAX_BYTES, "persistent revision source guard byte bound")
        h.update(len(raw).to_bytes(8, "big"))
        h.update(raw)

    for name, schema in db.execute("SELECT name,sql FROM sqlite_master WHERE type='table' "
                                   "AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall():
        if name == PERSISTENT_TABLE or (prefix_limits is not None and name in ("serial_persistent_runtime_checkpoints_v1", *continuation_tables)):
            continue
        add([name, schema])
        rowid = "WITHOUT ROWID" not in schema.upper()
        sql = ("SELECT rowid,* FROM " if rowid else "SELECT * FROM ") + _quote(name)
        params = ()
        if name == "social_population_revisions_v1":
            sql += " WHERE session<>? OR revision<2"
            params = (session,)
        elif name == "social_population_revision_heads_v1":
            sql += " WHERE session<>?"
            params = (session,)
        if prefix_limits is not None and name in prefix_limits:
            require(rowid and not params, "persistent revision prefix guard schema")
            sql += " WHERE rowid<=?"
            params = (prefix_limits[name],)
        columns = [r[1] for r in db.execute("PRAGMA table_info(" + _quote(name) + ")")]
        sql += " ORDER BY " + ("rowid" if rowid else ",".join(_quote(c) for c in columns))
        for row in db.execute(sql, params):
            count += 1
            require(count <= MAX_ROWS, "persistent revision source guard row bound")
            add([{"blob": v.hex()} if isinstance(v, bytes) else v for v in row])
    return {"sha256": h.hexdigest(), "rows": count, "bytes": size}


def _event_row(db, session):
    exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (PERSISTENT_TABLE,)).fetchone()
    require(exists is not None, "persistent revision event missing")
    row = db.execute("SELECT event,sha,plan,grant_record FROM social_serial_persistent_expansion_v1 "
                     "WHERE session=? AND length(plan)<=? AND length(event)<=? AND length(grant_record)<=?",
                     (session, MAX_PROOF, MAX_PROOF, MAX_PROOF)).fetchone()
    require(row is not None, "persistent revision event missing")
    event, sha, plan, grant = row
    e, p, g = json.loads(event), json.loads(plan), json.loads(grant)
    require(_hash(e) == sha and _hash(p) == e["plan_sha256"] and _hash(g) == e["grant_sha256"],
            "persistent revision stored proof digest")
    return e, sha, p, g


def validate_event(db, session, previous, current):
    """Used by the normal population history reader; no native allocation."""
    try:
        e, _, p, g = _event_row(db, session)
        require(set(e) == {"contract", "session", "previous", "current", "plan_sha256",
                          "grant_sha256", "source_guard", "revision", "execution_authorized"}
                and e["contract"] == CONTRACT and e["session"] == session
                and e["revision"] == 2 and e["previous"] == _hash(previous)
                and e["current"] == _hash(current) and e["execution_authorized"] is False,
                "persistent revision event identity")
        _validate(p, g, e["grant_sha256"], previous, current, session)
        guard = e["source_guard"]
        _hex(guard["sha256"])
        require(set(guard) == {"sha256", "rows", "bytes"} and type(guard["rows"]) is int
                and 0 <= guard["rows"] <= MAX_ROWS and type(guard["bytes"]) is int
                and 0 <= guard["bytes"] <= MAX_BYTES, "persistent revision guard schema")
        return True
    except ContractError:
        raise
    except (ValueError, KeyError, TypeError, IndexError, sqlite3.Error) as exc:
        raise ContractError("persistent revision stored event schema") from exc


def commit_expansion(source, audit, session, checkpoint, *, expected_plan_sha256, grant,
                     expected_grant_sha256, **preflight_options):
    """Revalidate actual independent evidence then append exactly one revision.

    No native weights allocated; no execution handle returned. Old APIs reject
    the three-revision chain. Caller is responsible for exclusive ownership.
    """
    try:
        _idle(source)
        _idle(audit)
        _hex(expected_plan_sha256)
        db = source.db
        chain = history(db, session)
        require(len(chain) == 2 and chain[-1][0]["credit_policy"] == FOUR_POLICY,
                "persistent revision stale or unsupported source")
        before = _source_guard(db, session)
        plan = plan_expansion(source, audit, session, checkpoint, **preflight_options)
        require(_hash(plan) == expected_plan_sha256, "persistent revision expected preflight pin")
        previous, parent = chain[-1]
        current = target_spec(plan)
        current_pin = _hash(current)
        _decode(_raw(current), current_pin)
        _validate(plan, grant, expected_grant_sha256, previous, current, session)
        event = {"contract": CONTRACT, "session": session, "previous": parent,
                 "current": current_pin, "revision": 2, "plan_sha256": expected_plan_sha256,
                 "grant_sha256": expected_grant_sha256, "source_guard": before,
                 "execution_authorized": False}
        e, p, g = _raw(event), _raw(plan), _raw(grant)
        require(all(len(s.encode("utf-8")) <= MAX_PROOF for s in (e, p, g)),
                "persistent revision proof size")
        db.execute("BEGIN IMMEDIATE")
        try:
            require(history(db, session) == chain and _source_guard(db, session) == before,
                    "persistent revision source changed before commit")
            db.execute("CREATE TABLE IF NOT EXISTS social_serial_persistent_expansion_v1("
                       "session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL,"
                       "plan TEXT NOT NULL,grant_record TEXT NOT NULL)")
            db.execute("INSERT INTO social_serial_persistent_expansion_v1 VALUES(?,?,?,?,?)",
                       (session, e, _hash(event), p, g))
            db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",
                       (session, 2, parent, _raw(current), current_pin))
            changed = db.execute("UPDATE social_population_revision_heads_v1 SET revision=2,spec_sha=? "
                                 "WHERE session=? AND revision=1 AND spec_sha=?", (current_pin, session, parent))
            require(changed.rowcount == 1 and history(db, session) == chain + [(current, current_pin)]
                    and _source_guard(db, session) == before, "persistent revision atomic prefix/head")
            db.commit()
        except BaseException:
            db.rollback()
            raise
        return {"event": event, "sha256": _hash(event), "population": current,
                "native_allocations": 0, "execution_authorized": False}
    except ContractError:
        raise
    except (sqlite3.Error, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        raise ContractError("persistent revision transaction/schema") from exc


def read_transition(live, original, audit, session, checkpoint, *, expected_event_sha256,
                    expected_grant_sha256, expected_plan_sha256, **preflight_options):
    """Cold independent proof readback of the frozen transition, not execution."""
    try:
        for host in (live, original, audit):
            _idle(host)
        dbs = [h.db for h in (live, original, audit)]
        paths = [d.execute("PRAGMA database_list").fetchone()[2] for d in dbs]
        files = [Path(p).resolve() for p in paths if p]
        require(len({id(d) for d in dbs}) == 3 and len(set(files)) == len(files),
                "persistent revision separate live/original/audit stores")
        chain = history(live.db, session)
        old = history(original.db, session)
        require(len(chain) == 3 and len(old) == 2 and chain[:2] == old,
                "persistent revision exact historical chain")
        event, pin, plan, grant = _event_row(live.db, session)
        require(pin == expected_event_sha256 and event["plan_sha256"] == expected_plan_sha256
                and event["grant_sha256"] == expected_grant_sha256,
                "persistent revision externally pinned event")
        require(event["source_guard"] == _source_guard(original.db, session) == _source_guard(live.db, session),
                "persistent revision preserved complete source prefix")
        actual = plan_expansion(original, audit, session, checkpoint, **preflight_options)
        require(actual == plan and _hash(actual) == expected_plan_sha256,
                "persistent revision independent actual preflight")
        _validate(actual, grant, expected_grant_sha256, old[-1][0], chain[-1][0], session)
        return {"event": event, "sha256": pin, "population": chain[-1][0],
                "native_allocations": 0, "execution_authorized": False}
    except ContractError:
        raise
    except (sqlite3.Error, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        raise ContractError("persistent revision cold readback schema") from exc
