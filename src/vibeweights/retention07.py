"""Externally retained lower bound for reopening a trusted classroom backup.

A marker is a consistency check, not an authentication credential. Without a
separate recent marker an internally valid old file is indistinguishable from
the current one. The classroom retains its single-writer contract.
"""
import re

from .dialog06s import Refused


def marker(classroom):
    classroom.version()  # Check the whole journal, its references and the live heads.
    number, sha = classroom._tip()
    return f"{number}.{sha}"


def require_marker(classroom, expected):
    """Allow a later descendant, reject a stale snapshot or a sibling history."""
    if not isinstance(expected, str) or not re.fullmatch(r"(?:0|[1-9][0-9]{0,17})\.[0-9a-f]{64}", expected):
        raise Refused("Ungültige Standkennung.")
    classroom.version()
    number, sha = expected.split(".")
    row = classroom.db.execute("SELECT sha FROM scope_events06s WHERE session=? AND number=?",
                               (classroom.session, int(number))).fetchone()
    if row != (sha,):
        raise Refused("Der geforderte Stand fehlt in dieser Sitzung.")
