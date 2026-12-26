"""Local BP lab. Only independent VWH1 heads over one immutable VWP2 root.

A receipt binds the entire reviewed membership, not just the head being
replaced. The append-only local journal is trusted. Its checksums detect
damage, not a forged database, false provenance or an externally replayed file.
"""
from contextlib import contextmanager, closing
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

import numpy as np

from .capsule11bo import import_head
from .population11bn import Population


def _name(value):
    if type(value) is not str or not re.fullmatch(r'[A-Za-z0-9._-]{1,80}', value):
        raise ValueError('invalid local identifier')
    return value


@dataclass(frozen=True)
class Offer:
    parent: str
    slot: str
    revision: int
    incumbent: str
    source: str
    capsule: bytes
    dependencies: tuple = ()


@dataclass(frozen=True)
class Snapshot:
    token: str
    model: bytes
    members: tuple  # (local slot, monotonically increasing revision, VWH1 key)

    def offer(self, slot, capsule, source):
        for name, revision, key in self.members:
            if slot == name:
                return Offer(self.token, name, revision, key, source, capsule)
        raise ValueError('unknown slot')


def preview(snapshot, offer):
    if (offer.parent != snapshot.token or type(offer.revision) is not int
            or (offer.slot, offer.revision, offer.incumbent) not in snapshot.members):
        raise ValueError('stale offer')
    if _name(offer.source) == "local-revert":
        raise ValueError("reserved source")
    if type(offer.dependencies) is not tuple or offer.dependencies:
        raise ValueError('only independent heads supported')
    # Import before removal so a replay under a new envelope cannot be a no-op.
    group, key = import_head(Population.decode(snapshot.model), offer.capsule)
    group.forget(offer.incumbent)
    return group, key


def assess(before, after, key, audio, votes, reserve):
    """Measure utility of the incumbent and replacement on recipient evidence."""
    audio, votes, reserve = map(np.asarray, (audio, votes, reserve))
    if (votes.shape != (100, 10) or audio.shape != (100, 480)
            or reserve.ndim != 2 or reserve.shape[1] != 480 or not len(reserve)
            or votes.dtype.kind != 'f' or not np.isfinite(votes).all()
            or np.any(votes < 0) or not np.allclose(votes.sum(axis=1), 1.)):
        raise ValueError('invalid recipient evidence')
    without = Population.decode(before.encode())
    without.forget(key)
    valid = votes.max(axis=1) >= .95
    y = votes.argmax(axis=1)
    def hits(group):
        return int(((group.predict(audio)[0].argmax(1) == y) & valid).sum())
    absent, old, new = map(hits, (without, before, after))
    changed = int((before.predict(reserve)[0].argmax(1)
                   != after.predict(reserve)[0].argmax(1)).sum())
    useful = int(valid.sum()) >= 50 and old >= absent + 2
    return dict(valid=int(valid.sum()), absent=absent, old=old, new=new,
                changes=changed, useful=useful, accept=useful and new >= old+2 and changed == 0)


def _digest(parent, slot, source, capsule):
    meta = json.dumps([parent, slot, source], separators=(',', ':')).encode()
    return sha256(meta + capsule).hexdigest()


class Journal:
    """One local lineage. SQLite serializes writers, including competing reviewers."""

    def __init__(self, path):
        self.path = Path(path).resolve()

    @classmethod
    def create(cls, path, root, *, core, profile):
        if Population.decode(root).keys or type(core) is not bytes or type(profile) is not bytes:
            raise ValueError('expected empty founder and opaque local markers')
        obj = cls(path)
        # Exclusive creation prevents accidental adoption of an existing lineage.
        obj.path.touch(exist_ok=False)
        with obj._open(write=True) as db:
            db.execute('CREATE TABLE origin (base BLOB, core BLOB, profile BLOB, token TEXT, tail TEXT)')
            db.execute('CREATE TABLE history (id INTEGER PRIMARY KEY, slot TEXT, source TEXT, '
                       'capsule BLOB, token TEXT UNIQUE)')
            initial = cls._origin(root, core, profile)
            db.execute('INSERT INTO origin VALUES (?,?,?,?,?)',
                       (root, core, profile, initial, initial))
        return obj

    @staticmethod
    def _origin(root, core, profile):
        return sha256(b''.join(sha256(data).digest() for data in (root, core, profile))).hexdigest()

    @contextmanager
    def _open(self, *, write=False):
        with closing(sqlite3.connect(self.path.as_uri()+'?mode=rw', uri=True, timeout=5)) as db:
            with db:
                db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
                yield db

    @classmethod
    def _load(cls, db):
        (root, core, profile, token, tail), = db.execute('SELECT * FROM origin')
        if cls._origin(root, core, profile) != token:
            raise ValueError('damaged founder')
        group = Population.decode(root)
        if group.keys:
            raise ValueError('unexpected founder membership')
        heads, owners = {}, {}
        for i, (seq, slot, source, capsule, stored) in enumerate(
                db.execute('SELECT * FROM history ORDER BY id'), 1):
            token = _digest(token, _name(slot), _name(source), capsule)
            if seq != i or token != stored:
                raise ValueError('damaged revision chain')
            group, key = import_head(group, capsule)
            # All predecessors must remain available for independent reversion.
            if owners.setdefault(key, slot) != slot:
                raise ValueError('conflicting historical ownership')
            revision, prior = heads.get(slot, (0, None))
            if prior is not None:
                group.forget(prior)
            heads[slot] = (revision+1, key)
        if token != tail:
            raise ValueError('damaged journal tail')
        return Snapshot(token, group.encode(), tuple((s, *heads[s]) for s in sorted(heads)))

    def read(self):
        with self._open() as db:
            return self._load(db)

    def markers(self):
        with self._open() as db:
            self._load(db)
            return db.execute('SELECT core, profile FROM origin').fetchone()

    @classmethod
    def _append(cls, db, current, slot, source, capsule):
        token = _digest(current.token, _name(slot), _name(source), capsule)
        db.execute('INSERT INTO history(slot,source,capsule,token) VALUES (?,?,?,?)',
                   (slot, source, capsule, token))
        db.execute("UPDATE origin SET tail=?", (token,))
        return cls._load(db)

    def enroll(self, slot, capsule, source, parent):
        """Install an independent, already locally trained head into a new slot."""
        with self._open(write=True) as db:
            current = self._load(db)
            if _name(source) == "local-revert":
                raise ValueError("reserved source")
            if parent != current.token or any(s == slot for s, _, _ in current.members):
                raise ValueError('stale or occupied slot')
            import_head(Population.decode(current.model), capsule)
            return self._append(db, current, slot, source, capsule)

    def consider(self, offer, audio, votes, reserve):
        current = self.read()
        trial, _ = preview(current, offer)
        result = assess(Population.decode(current.model), trial, offer.incumbent,
                        audio, votes, reserve)
        if not result['accept']:
            return current, result
        with self._open(write=True) as db:
            locked = self._load(db)
            if current != locked:
                raise ValueError('membership changed during review')
            saved = self._append(db, locked, offer.slot, offer.source, offer.capsule)
            if saved.model != trial.encode():
                raise ValueError('reviewed candidate changed')
            return saved, result

    def revert(self, slot, revision, parent):
        """Restore the predecessor at a NEW revision. Other slots remain live."""
        with self._open(write=True) as db:
            current = self._load(db)
            if (parent != current.token or type(revision) is not int or revision < 2
                    or not any(s == slot and r == revision for s, r, _ in current.members)):
                raise ValueError('stale or missing predecessor')
            capsule, = db.execute('SELECT capsule FROM history WHERE slot=? '
                                  'ORDER BY id DESC LIMIT 1 OFFSET 1', (slot,)).fetchone()
            return self._append(db, current, slot, 'local-revert', capsule)
