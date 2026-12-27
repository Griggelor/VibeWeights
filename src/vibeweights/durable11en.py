"""One trusted local authority for authenticated ED3 corrections and answers.

A charge means acceptance here, never a remote side effect. Each handle is a
snapshot. Reopen after submitting, including after exceptions or lost replies.
"""
from contextlib import closing
from hashlib import sha256
import hmac
import json
from pathlib import Path
import sqlite3

from .resume11ed3 import Restartable, _encode


def sign(secret, request, answer):
    """Teacher side. The coordinator and that teacher share a private key."""
    if type(answer) is not int or not 0 <= answer < 6:
        raise ValueError('invalid label')
    return hmac.digest(secret, _encode(['vw-en-answer-1', request, answer]), 'sha256')


def _digest(obj):
    return sha256(_encode(obj)).hexdigest()


class RevisionJob:
    """An ordered teacher roster alternates by lifetime booking number.

    Initial history is trusted. Only the current completed path feeds the next
    revision. No searching archived receipts for labels from older revisions.
    """
    def __init__(self, path, budget, offers, policy, history, *, session, teachers,
                 create=False, margin=.25):
        if (type(budget) is not int or not 0 <= budget <= 4096
                or type(create) is not bool or type(session) is not str
                or not 1 <= len(session) <= 128 or type(teachers) is not dict
                or not 2 <= len(teachers) <= 128
                or any(type(t) is not str or not 1 <= len(t) <= 128
                       or type(k) is not bytes or len(k) != 32 for t, k in teachers.items())
                or len(set(teachers.values())) != len(teachers)
                or type(history) is not dict or not history):
            raise ValueError('invalid plan, authority or budget')
        self._keys = teachers.copy()
        self._plan = offers, policy
        self._margin = margin
        self._budget = budget
        self._uri = Path(path).resolve().as_uri() + '?mode=rw'
        first = next(iter(history))
        original = Restartable(offers, policy, history, first, history[first], margin=margin)
        self._root = _digest(['vw-en-1', session, budget, offers, policy, margin,
                              list(history.items()),
                              [(t, sha256(k).hexdigest()) for t, k in teachers.items()]])
        original.advance()
        initial = self._pack(0, history, first, history[first], original)
        if create:
            raw = initial
            Path(path).touch(exist_ok=False)
            with closing(self._open()) as db, db:
                db.execute('BEGIN IMMEDIATE')
                db.execute('CREATE TABLE job(id INTEGER PRIMARY KEY CHECK(id=1), raw BLOB, tip TEXT)')
                db.execute('CREATE TABLE receipts(n INTEGER PRIMARY KEY, request BLOB UNIQUE, '
                           'answer INTEGER, mac BLOB, checkpoint TEXT)')
                db.execute('INSERT INTO job VALUES(1,?,?)',
                           (raw, _digest([self._root, sha256(raw).hexdigest()])))
        with closing(self._open()) as db, db:
            db.execute('BEGIN')
            row = db.execute('SELECT raw,tip FROM job WHERE id=1').fetchone()
            receipts = db.execute('SELECT * FROM receipts ORDER BY n LIMIT 4097').fetchall()
        if not row or type(row[0]) is not bytes or len(receipts) > budget:
            raise ValueError('missing or oversized job')
        raw, self._tip = row
        last = sha256(initial).hexdigest()
        tip = _digest([self._root, last])
        revision = 0
        for n, (seq, req, answer, mac, checkpoint) in enumerate(receipts):
            request = json.loads(req)
            if (seq != n or req != _encode(request) or request[:2] != [tip, self._owner(n)]
                    or not hmac.compare_digest(sign(self._keys[self._owner(n)], request, answer), mac)):
                raise ValueError('damaged receipt or changed plan')
            revision += int(request[2] == 'correct')
            tip = _digest([request, answer, mac.hex(), checkpoint])
            last = checkpoint
        if self._tip != tip or last != sha256(raw).hexdigest():
            raise ValueError('damaged state or changed plan')
        self._used = len(receipts)
        self._revision = revision
        rev, entries, i, y, snapshot = json.loads(raw)
        self._history, self._index, self._answer = dict(entries), i, y
        encoded = _encode(snapshot)
        self._repair = Restartable.restore(encoded, sha256(encoded).hexdigest(),
                                            *self._plan, self._history, i, y, margin=margin)
        if raw != self._pack(revision, self._history, i, y, self._repair):
            raise ValueError('inconsistent revision')

    @staticmethod
    def _pack(revision, history, i, y, repair):
        return _encode([revision, list(history.items()), i, y, json.loads(repair.snapshot())])

    def _owner(self, n):
        return tuple(self._keys)[n % len(self._keys)]

    def _open(self):
        db = sqlite3.connect(self._uri, uri=True, timeout=15)
        db.execute('PRAGMA synchronous=FULL')
        return db

    @property
    def used(self):
        return self._used

    @property
    def revision(self):
        return self._revision

    @property
    def path(self):
        return self._repair.path

    def _current(self, db):
        if db.execute('SELECT tip FROM job WHERE id=1').fetchone() != (self._tip,):
            raise ValueError('stale client')

    def result(self):
        """Read a completed model at this revision, or None while pending."""
        with closing(self._open()) as db:
            self._current(db)
        return self._repair.advance()

    def _request(self, correction):
        if self.used >= self._budget:
            raise ValueError('budget exhausted')
        if correction is None:
            i = self._repair.pending
            if i is None:
                raise ValueError('already complete')
            return self._tip, self._owner(self.used), 'answer', self.revision, i
        if (self._repair.pending is not None or type(correction) is not int
                or correction not in self.path):
            raise ValueError('expected completed path and active index')
        return self._tip, self._owner(self.used), 'correct', self.revision + 1, correction

    def request(self, correction=None):
        with closing(self._open()) as db:
            self._current(db)
        return self._request(correction)

    def submit(self, request, answer, mac):
        """Commit once. Only an exact retry of the latest receipt returns False."""
        if (type(request) is not tuple or len(request) != 5
                or type(request[1]) is not str or request[1] not in self._keys
                or type(mac) is not bytes
                or not hmac.compare_digest(sign(self._keys[request[1]], request, answer), mac)):
            raise ValueError('unverified teacher or reply')
        with closing(self._open()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            item = db.execute('SELECT request,answer,mac,checkpoint FROM receipts '
                              'ORDER BY n DESC LIMIT 1').fetchone()
            if item and item[:3] == (_encode(request), answer, mac):
                if db.execute('SELECT tip FROM job').fetchone() != (
                        _digest([request, answer, mac.hex(), item[3]]),):
                    raise ValueError('inconsistent receipt')
                return False
            self._current(db)
            _, _, kind, rev, index = request
            if _encode(request) != _encode(self._request(index if kind == 'correct' else None)):
                raise ValueError('wrong teacher, revision or index')
            if kind == 'correct':
                labels = self._history.copy()
                labels[self._index] = self._answer
                labels.update(json.loads(self._repair.snapshot())['extra'])
                history = {i: labels[i] for i in self.path}
                i, y = index, answer
                if history[i] == y:
                    raise ValueError('unchanged correction')
                repair = Restartable(*self._plan, history, i, y, margin=self._margin)
                repair.advance()
            else:
                history, i, y = self._history, self._index, self._answer
                raw = self._repair.snapshot()
                repair = Restartable.restore(raw, sha256(raw).hexdigest(), *self._plan,
                                             history, i, y, margin=self._margin)
                repair.advance(1, lambda _: answer)
            raw = self._pack(rev, history, i, y, repair)
            checkpoint = sha256(raw).hexdigest()
            tip = _digest([request, answer, mac.hex(), checkpoint])
            db.execute('INSERT INTO receipts VALUES(?,?,?,?,?)',
                       (self.used, _encode(request), answer, mac, checkpoint))
            db.execute('UPDATE job SET raw=?,tip=? WHERE id=1', (raw, tip))
        return True
