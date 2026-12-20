"""PT08 diagnostic archives; never installs or releases an offspring.

The SQLite image includes the social learning heads and their journal.  The
archive is an integrity-checked transport, not an authentication mechanism.
"""
import base64
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import tempfile

from .birth06n import BindingPeer
from .dialogue_learning import require


def _digest(raw):
    return sha256(raw).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def archive(child, sensor, database):
    """Capture immutable offspring, sensory basis and a committed SQLite image."""
    child.assert_live()
    require(not database.in_transaction, "cannot archive an uncommitted journal")
    material = child.dumps()
    basis = sensor.dumps()
    # Also support Python 3.10 and builds without sqlite3_serialize.
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "journal.db"
        output = sqlite3.connect(target)
        try:
            database.backup(output)
        finally:
            output.close()
        image = target.read_bytes()
    require(image.startswith(b"SQLite format 3\x00"), "not a SQLite image")
    pieces = {"child": material, "sensor": basis, "database": image}
    body = {name: {"sha256": _digest(data), "data": base64.b64encode(data).decode("ascii")}
            for name, data in pieces.items()}
    body.update(version="PT08-archive-1", child_identity=child.artifact_sha256)
    raw = _canonical(body)
    return raw, _digest(raw)


def unpack(raw, expected):
    """Verify every component before returning bytes; never execute archive data."""
    require(type(raw) is bytes and type(expected) is str and _digest(raw) == expected,
            "archive identity mismatch")
    try:
        body = json.loads(raw)
        require(set(body) == {"version", "child_identity", "child", "sensor", "database"}
                and body["version"] == "PT08-archive-1" and _canonical(body) == raw,
                "invalid archive format")
        pieces = {}
        for name in ("child", "sensor", "database"):
            item = body[name]
            require(set(item) == {"sha256", "data"}, "invalid archive component")
            value = base64.b64decode(item["data"], validate=True)
            require(_digest(value) == item["sha256"], "archive component mismatch")
            pieces[name] = value
        require(pieces["database"].startswith(b"SQLite format 3\x00"), "invalid database")
        child = BindingPeer.loads(pieces["child"], body["child_identity"])
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        raise ValueError("invalid PT08 archive") from exc
    return child, pieces["sensor"], pieces["database"]


def review(cohort, *, required, opportunities, call_budget):
    """Plan a reversible withdrawal order, keeping the last verified provider.

    Input is frozen after assistance ends. 'required' is the audited skill set,
    including rare controls. The caller must validate the archive AND restoration
    before setting restored=True. No production journal is changed here.
    """
    require(type(required) is frozenset and required and
            all(type(s) is str and s for s in required), "skill inventory")
    require(type(opportunities) is int and opportunities > 0 and
            type(call_budget) is int and call_budget > 0 and type(cohort) is dict and cohort,
            "positive exposure budget")
    providers = {s: set() for s in required}
    usable, decisions = [], {}
    for owner, row in cohort.items():
        require(type(owner) is str and owner and type(row) is dict
                and set(row) == {"exposures", "calls", "uses", "restored", "verified"}
                and type(row["restored"]) is bool and type(row["verified"]) is frozenset
                and row["verified"] <= required
                and all(type(row[k]) is int and row[k] >= 0 for k in ("exposures", "calls", "uses")),
                "invalid probation record")
        if row["exposures"] != opportunities or row["calls"] > call_budget:
            decisions[owner] = "unmatched"
            continue
        for skill in row["verified"]:
            providers[skill].add(owner)
        if row["uses"] or not row["restored"]:
            decisions[owner] = "used" if row["uses"] else "restore-required"
        else:
            usable.append(owner)
    # Decide sequentially. Two equivalent unused children cannot both rely
    # on one another as a fallback and disappear in the same round.
    missing = sorted(s for s, owners in providers.items() if not owners)
    for owner in sorted(usable, key=lambda x: (-cohort[x]["calls"], x)):
        skills = cohort[owner]["verified"]
        if missing:
            decisions[owner] = "coverage-incomplete"
        elif any(providers[s] == {owner} for s in skills):
            decisions[owner] = "last-provider"
        else:
            decisions[owner] = "archive"
            for skill in skills:
                providers[skill].remove(owner)
    return dict(decisions=decisions, missing=missing,
                remaining={s: sorted(owners) for s, owners in providers.items()})
