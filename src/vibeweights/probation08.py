"""PT08 diagnostic archives; never installs or releases an offspring.

The SQLite image includes the social learning heads and their journal.  The
archive is an integrity-checked transport, not an authentication mechanism.
"""
import base64
from hashlib import sha256
import json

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
    image = database.serialize()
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
