"""Transactional local VWH1 + VWT1 revisions for the BW laboratory.

A trusted local database serializes writers. Hashes detect stale or damaged
records, not malicious rewriting or replacement by a complete older database.
"""
from dataclasses import dataclass
from hashlib import sha256
from secrets import token_bytes

import numpy as np

from .capsule11bo import import_head
from .population11bn import Population
from .routing11bt import Router
from .team11bw import Team, encode, solo
from .upgrade11bp import Journal as _BPJournal, _name


@dataclass(frozen=True)
class Offer:
    parent: str
    slot: str
    revision: int
    incumbent: str
    source: str
    capsule: bytes
    detector: bytes
    dependencies: tuple = ()


@dataclass(frozen=True)
class Snapshot:
    token: str
    model: bytes
    team: bytes | None
    members: tuple

    def offer(self, slot, capsule, detector, source):
        for name, revision, key in self.members:
            if slot == name:
                return Offer(self.token, name, revision, key, source, capsule, detector)
        raise ValueError('unknown slot')


def _source(source):
    if _name(source) == 'local-revert':
        raise ValueError('reserved source')
    return source


def _digest(*parts):
    h = sha256(b'BX1')
    for part in parts:
        if type(part) is str:
            part = part.encode('ascii')
        if type(part) is not bytes:
            raise ValueError('invalid revision field')
        h.update(sha256(part).digest())
    return h.hexdigest()


def _add(group, capsule, detector):
    if type(detector) is not bytes:
        raise ValueError('missing detector')
    updated, key = import_head(group, capsule)
    Router(solo(updated, key), detector)
    return updated, key


def preview(snapshot, offer):
    if (type(offer) is not Offer or type(offer.parent) is not str or offer.parent != snapshot.token
            or type(offer.revision) is not int or type(offer.incumbent) is not str
            or (_name(offer.slot), offer.revision, offer.incumbent) not in snapshot.members):
        raise ValueError('stale offer')
    _source(offer.source)
    if type(offer.dependencies) is not tuple or offer.dependencies:
        raise ValueError('only independent heads supported')
    before = Team(snapshot.team)
    # Import first, so no-op replays and duplicates fail before removal.
    group, key = _add(before.group, offer.capsule, offer.detector)
    group.forget(offer.incumbent)
    detectors = dict(before.detectors)
    del detectors[offer.incumbent]
    detectors[key] = offer.detector
    return encode(group.encode(), detectors), key


def assess(before, after, key, audio, votes, reserve):
    """Compare BW decisions with the incumbent, its removal and its replacement."""
    audio, votes, reserve = map(np.asarray, (audio, votes, reserve))
    if (audio.ndim != 2 or len(audio) not in (60, 100) or audio.shape[1] != 480
            or votes.shape != (len(audio), 10) or votes.dtype.kind != 'f'
            or not np.isfinite(votes).all() or np.any(votes < 0)
            or not np.allclose(votes.sum(axis=1), 1.) or reserve.ndim != 2
            or reserve.shape[1] != 480 or not len(reserve)):
        raise ValueError('invalid recipient evidence')
    old, new = Team(before), Team(after)
    remaining = Population.decode(old.group.encode())
    remaining.forget(key)
    detectors = dict(old.detectors)
    del detectors[key]
    absent = Team(encode(remaining.encode(), detectors)) if detectors else remaining
    valid = votes.max(axis=1) >= .95
    target = votes.argmax(axis=1)

    def hits(reader):
        return int(((reader.predict(audio)[0].argmax(1) == target) & valid).sum())

    missing, current, proposed = map(hits, (absent, old, new))
    changes = int((old.predict(reserve)[0].argmax(1) != new.predict(reserve)[0].argmax(1)).sum())
    count = int(valid.sum())
    useful = 2*count >= len(audio) and current >= missing+2
    return dict(valid=count, absent=missing, old=current, new=proposed, changes=changes,
                useful=useful, accept=useful and proposed >= current+2 and changes == 0)


class Journal(_BPJournal):
    """Reuse BP connection lifetime, BEGIN IMMEDIATE, read and marker checks only."""

    @classmethod
    def create(cls, path, root, *, core, profile):
        if Population.decode(root).keys or type(core) is not bytes or type(profile) is not bytes:
            raise ValueError('expected empty founder and opaque local markers')
        obj = cls(path)
        obj.path.touch(exist_ok=False)
        with obj._open(write=True) as db:
            db.execute('CREATE TABLE origin (base BLOB, core BLOB, profile BLOB, '
                       'lineage BLOB, tail TEXT)')
            db.execute('CREATE TABLE history (id INTEGER PRIMARY KEY, slot TEXT, source TEXT, '
                       'capsule BLOB, detector BLOB, token TEXT UNIQUE)')
            lineage = token_bytes(32)
            initial = _digest(lineage, root, core, profile)
            db.execute('INSERT INTO origin VALUES (?,?,?,?,?)', (root, core, profile, lineage, initial))
        return obj

    @classmethod
    def _load(cls, db):
        (root, core, profile, lineage, tail), = db.execute('SELECT * FROM origin')
        if any(type(x) is not bytes for x in (core, profile, lineage)) or len(lineage) != 32:
            raise ValueError('invalid origin')
        token = _digest(lineage, root, core, profile)
        group = Population.decode(root)
        if group.keys:
            raise ValueError('unexpected founder membership')
        slots, owners, detectors = {}, {}, {}
        for i, (seq, slot, source, capsule, detector, stored) in enumerate(
                db.execute('SELECT * FROM history ORDER BY id'), 1):
            token = _digest(token, _name(slot), _name(source), capsule, detector)
            if seq != i or token != stored:
                raise ValueError('damaged revision chain')
            group, key = _add(group, capsule, detector)
            if owners.setdefault(key, slot) != slot:
                raise ValueError('conflicting historical ownership')
            revision, prior = slots.get(slot, (0, None))
            if prior is not None:
                group.forget(prior)
                del detectors[prior]
            slots[slot] = (revision+1, key)
            detectors[key] = detector
        if token != tail:
            raise ValueError('damaged journal tail')
        model = group.encode()
        team = encode(model, detectors) if detectors else None
        return Snapshot(token, model, team, tuple((s, *slots[s]) for s in sorted(slots)))

    @classmethod
    def _append(cls, db, current, slot, source, capsule, detector):
        if type(capsule) is not bytes or type(detector) is not bytes:
            raise ValueError('immutable packet required')
        token = _digest(current.token, _name(slot), _name(source), capsule, detector)
        db.execute('INSERT INTO history(slot,source,capsule,detector,token) VALUES (?,?,?,?,?)',
                   (slot, source, capsule, detector, token))
        db.execute('UPDATE origin SET tail=?', (token,))
        # Validate even the newly inserted row before SQLite commits either write.
        return cls._load(db)

    def enroll(self, slot, capsule, detector, source, parent):
        """Install an independently trained local specialist in a new slot."""
        _source(source)
        with self._open(write=True) as db:
            current = self._load(db)
            if (type(parent) is not str or parent != current.token
                    or any(name == _name(slot) for name, _, _ in current.members)):
                raise ValueError('stale or occupied slot')
            return self._append(db, current, slot, source, capsule, detector)

    def consider(self, offer, audio, votes, reserve):
        current = self.read()
        trial, _ = preview(current, offer)
        # VWM1 alone says nothing about local ownership or source.
        expected = _digest(current.token, offer.slot, offer.source, offer.capsule, offer.detector)
        result = assess(current.team, trial, offer.incumbent, audio, votes, reserve)
        with self._open(write=True) as db:
            locked = self._load(db)
            if current != locked:
                raise ValueError('membership changed during review')
            if not result['accept']:
                return locked, result
            saved = self._append(db, locked, offer.slot, offer.source, offer.capsule, offer.detector)
            if saved.team != trial or saved.token != expected:
                raise ValueError('reviewed candidate changed')
            return saved, result

    def revert(self, slot, revision, parent):
        """Append the previous complete pair under a fresh revision."""
        with self._open(write=True) as db:
            current = self._load(db)
            if (type(parent) is not str or parent != current.token or type(revision) is not int
                    or revision < 2 or not any(name == _name(slot) and rev == revision
                                              for name, rev, _ in current.members)):
                raise ValueError('stale or missing predecessor')
            capsule, detector = db.execute('SELECT capsule,detector FROM history WHERE slot=? '
                                           'ORDER BY id DESC LIMIT 1 OFFSET 1', (slot,)).fetchone()
            return self._append(db, current, slot, 'local-revert', capsule, detector)
