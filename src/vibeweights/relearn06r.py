"""Online, diagnostic correction of a single outgoing invitation.

Only frozen PT06N text episodes supply evidence. The two directed SGD
updates per observation are committed together with a separate receipt.
The monitor never returns a proposed answer for user consumption.
"""
import json
import random

import torch

from .dialogue_learning import pin, require
from .environment import identifier
from .network06n import EXCHANGE, episode
from .peer06m import ClassroomPeer
from .perception06n import Sensor, contrast
from .qwen3_fragments import _hash
from .social_learning import ACCEPT_THRESHOLD, INVITE_THRESHOLD
from .social_native_reception import install
from .social_native_text import POLICY


def _setup(pop):
    require(not pop.db.in_transaction and pop.credit_policy == POLICY
            and pop.head_policy == "online-sgd-v1" and 3 <= len(pop.cores) <= 4
            and all(type(p) is ClassroomPeer for p in pop.cores.values()),
            "PT06R requires independent online classroom peers")
    install(pop.db)
    pop.db.execute("""CREATE TABLE IF NOT EXISTS social_contrasts06r_v1(
        sequence INTEGER PRIMARY KEY, session TEXT NOT NULL, episode TEXT NOT NULL,
        coordinate INTEGER NOT NULL, receipt TEXT NOT NULL, sha TEXT NOT NULL,
        UNIQUE(session,episode))""")


def _state(pop, session, coordinate):
    """Distinguish local interference between observations from concurrent writes."""
    for peer in pop.cores.values():
        peer.assert_live()
    heads = [(a, b, *pop._head(session, a, b)) for a in sorted(pop.cores)
             for b in [""] + sorted(set(pop.cores) - {a})]
    reception = pop.db.execute(
        "SELECT owner, revision, sha FROM social_reception_heads_v1 WHERE session=? "
        "ORDER BY owner, revision", (session,)).fetchall()
    local = [(a, b, float(w[coordinate])) for a, b, w, _, _ in heads]
    versions = [(a, b, n, sha) for a, b, _, n, sha in heads]
    return pin([pop.spec, local, reception]), pin([versions, reception])


def _latest(db, session, coordinate):
    row = db.execute("SELECT episode, receipt, sha FROM social_contrasts06r_v1 "
                     "WHERE session=? AND coordinate=? ORDER BY sequence DESC LIMIT 1",
                     (session, coordinate)).fetchone()
    if not row:
        return None
    data = json.loads(row[1])
    require(pin(data) == row[2] and data["episode"] == row[0] and data["session"] == session
            and data["coordinate"] == coordinate, "contrast receipt mismatch")
    return data


def _read(db, session, uid, expected):
    row = db.execute("SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 "
                     "WHERE session=? AND episode=?", (session, uid)).fetchone()
    require(row is not None, "missing social evidence")
    r = json.loads(row[1])
    require(row[0] == r["spec_sha256"] and row[2] == expected == _hash(r)
            and r["session"] == session and r["episode"] == uid
            and r["oracle_id"] == "pt06n-sole-answer-v1" and not r["updates"]
            and r["released"] is None and r["native_text"]["budget"] == EXCHANGE
            and not r["native_text"]["reception"]["updates"], "changed social evidence")
    return r


def _probes(others, old, start):
    """One draw per *other* available partner. Never order by reward."""
    found = {old}
    for seed in range(start, start + 512):
        peer = random.Random(seed).sample(others, 1)[0]
        if peer not in found:
            found.add(peer)
            yield peer, seed
        if len(found) == len(others):
            return
    raise ValueError("Incomplete draw coverage")


def _useful(r):
    return (r["verified"] and all(v["terminated"] for v in r["contributions"].values())
            and all(not r["without"][p]["verified"] and r["marginal"][p] > 0
                    and not r["native_text"]["solo"][p]["verified"] for p in r["members"]))


def _assess(pop, sensor, session, uid, text, judge, seed):
    natural = episode(pop, sensor, session, uid, text, judge)
    records = [natural]
    if natural["verified"]:
        return records, "verified", None
    active = natural["self_activated"]
    if len(active) != 1 or len(natural["members"]) != 2:
        return records, "no-invited-pair", None
    reader = active[0]
    old, = set(natural["members"]) - {reader}
    invites = [(e["owner"], e["peer"]) for e in natural["events"] if e["kind"] == "INVITE"]
    require(not natural["shot_ids"] and invites == [(reader, old)] and natural["core_calls"] == 6,
            "no unique natural invitation")
    winners = []
    others = sorted(set(pop.cores) - {reader})
    for i, (peer, draw) in enumerate(_probes(others, old, seed)):
        r = episode(pop, sensor, session, f"{uid}.probe{i}", text, judge,
                    shots=1, seed=draw, recall=False)
        require(r["self_activated"] == [reader] and r["shot_ids"] == [peer]
                and r["members"] == sorted([reader, peer]) and r["core_calls"] == 6
                and not any(e["kind"] == "INVITE" for e in r["events"]), "unexpected partner")
        records.append(r)
        if r["verified"]:
            winners.append((peer, _useful(r)))
    if len(winners) != 1 or not winners[0][1]:
        return records, "no-unique-replacement", None
    return records, "pending", [reader, old, winners[0][0]]


def _apply(pop, session, x, coordinate, route, evidence_ids):
    reader, old, new = route
    updates = []
    for uid in evidence_ids:
        for peer, reward in ((old, -1.), (new, 1.)):
            u = pop._update(session, uid, reader, peer, x, reward, .2)
            updates.append(dict(u, episode=uid))
    invited = [p for p in sorted(pop.cores) if p != reader and
               float(pop._head(session, reader, p)[0][coordinate]) > INVITE_THRESHOLD]
    require(invited == [new] and float(pop._head(session, new, "")[0][coordinate])
            >= ACCEPT_THRESHOLD, "unresolved invitation threshold")
    return updates


def observe(pop, sensor, session, uid, text, judge, *, seed=0):
    """Monitor one supervised turn. A probe answer is never substituted.

    Call for every teaching turn. A matching successful turn clears a pending
    observation. Frozen evaluations outside this API do not teach or reset it.
    Uses a trusted single-writer journal, one fresh ID per observation.
    """
    require(type(sensor) is Sensor and sensor.identity == pop.impulse_source_sha256
            and type(seed) is int and 0 <= seed <= 2**63 - 512
            and len(identifier(uid)) <= 120, "invalid monitor input")
    identifier(session)
    _setup(pop)
    x = sensor.impulse(text)
    coordinate = x.index(1.)
    db = pop.db
    before = _state(pop, session, coordinate)
    prior = _latest(db, session, coordinate)
    records, decision, route = _assess(pop, sensor, session, uid, text, judge, seed)
    refs = [[r["episode"], _hash({k:v for k,v in r.items() if k != "historical"})] for r in records]
    report = dict(session=session, episode=uid, coordinate=coordinate, state=before[0],
                  decision=decision, route=route, evidence=refs, updates=[],
                  natural_correct=records[0]["verified"], probes=len(records)-1,
                  calls=sum(r["core_calls"] for r in records),
                  oracle_calls=sum(r["oracle_calls"] for r in records))
    db.execute("BEGIN IMMEDIATE")
    try:
        pop._bind(session)
        require(before == _state(pop, session, coordinate)
                and prior == _latest(db, session, coordinate), "concurrent change")
        for key, sha in refs:
            _read(db, session, key, sha)
        if (route and not x[-1] and prior and prior["decision"] == "pending"
                and prior["state"] == before[0] and prior["route"] == route):
            old = [_read(db, session, key, sha) for key, sha in prior["evidence"]]
            try:
                distinct = contrast(old[0]["payload"], text) == sensor.patterns[coordinate]
            except ValueError:
                distinct = False
            if distinct:
                report["previous"] = prior["episode"]
                report["updates"] = _apply(pop, session, torch.tensor(x, dtype=torch.float32),
                                            coordinate, route, [prior["episode"], uid])
                report["decision"] = "corrected"
        db.execute("INSERT INTO social_contrasts06r_v1(session,episode,coordinate,receipt,sha) "
                   "VALUES(?,?,?,?,?)", (session, uid, coordinate,
                                         json.dumps(report, sort_keys=True), pin(report)))
        db.commit()
        return report
    except BaseException:
        db.rollback()
        raise
