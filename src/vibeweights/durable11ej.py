"""One local ED3 job per trusted SQLite file. The teacher must deduplicate keys."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3

from .resume11ed3 import Restartable, _encode


def _digest(raw, budget, key, session):
    return sha256(_encode(["vw-ej-1", session, budget, key]) + raw).hexdigest()


class Durable:
    """Fixed lifetime budget. Discard this handle after any exception.

    Keys bind the session, plan and answered prefix. Use a fresh
    session id for independent experiments with identical inputs.
    """

    def __init__(self, path, budget, *args, session, create=False, margin=.25):
        if type(budget) is not int or not 0 <= budget <= 128:
            raise ValueError('invalid lifetime budget')
        if type(session) is not str or not 1 <= len(session) <= 128:
            raise ValueError("expected unique session id")
        self._session = session
        self._budget = budget
        self._uri = Path(path).resolve().as_uri() + '?mode=rw'
        if type(create) is not bool:
            raise ValueError("invalid creation mode")
        if create:
            repair = Restartable(*args, margin=margin)
            repair.advance()
            raw = repair.snapshot()
            Path(path).touch(exist_ok=False)
            with closing(self._open()) as db, db:
                db.execute('CREATE TABLE job(id INTEGER PRIMARY KEY CHECK(id=1), raw BLOB, key TEXT, digest TEXT)')
                db.execute('INSERT INTO job VALUES(1,?,?,?)', (raw, None, _digest(raw, budget, None, session)))
        with closing(self._open()) as db:
            row = db.execute('SELECT raw,key,digest FROM job WHERE id=1').fetchone()
        if not row:
            raise ValueError('missing job')
        raw, self._key, self._version = row
        if type(raw) is not bytes or self._version != _digest(raw, budget, self._key, session):
            raise ValueError('damaged job or changed budget')
        self._repair = Restartable.restore(raw, sha256(raw).hexdigest(), *args, margin=margin)
        if self.used > budget or (self._key is not None and
                                  (self.pending is None or self._key != self._request(raw))):
            raise ValueError('invalid reservation')
        self._started = False

    def _request(self, raw):
        return sha256(_encode(["question", self._session]) + raw).hexdigest()

    def _open(self):
        db = sqlite3.connect(self._uri, uri=True)
        db.execute('PRAGMA synchronous=FULL')
        return db

    @property
    def used(self):
        return self._repair.used + int(self._key is not None)

    @property
    def pending(self):
        return self._repair.pending

    @property
    def path(self):
        return self._repair.path

    def _store(self, raw, key):
        digest = _digest(raw, self._budget, key, self._session)
        with closing(self._open()) as db, db:
            changed = db.execute('UPDATE job SET raw=?, key=?, digest=? WHERE id=1 AND digest=?',
                                 (raw, key, digest, self._version))
            if changed.rowcount != 1:
                raise ValueError('stale job handle')
        self._key, self._version = key, digest

    def advance(self, teach):
        """Retry a reserved request even at the budget limit. Reopen to retry."""
        if self._started or not callable(teach):
            raise ValueError('expected fresh handle and teacher')
        # A different handle may already have completed a reserved call.
        # Reject a known stale snapshot before consulting the teacher.
        with closing(self._open()) as db:
            row = db.execute('SELECT digest FROM job WHERE id=1').fetchone()
        if row != (self._version,):
            raise ValueError('stale job handle')
        self._started = True
        while self.pending is not None:
            if self._key is None:
                if self.used >= self._budget:
                    return None
                raw = self._repair.snapshot()
                self._store(raw, self._request(raw))
            answer = teach(self._key, self.pending)
            if type(answer) is not int or not 0 <= answer < 6:
                raise ValueError('invalid teacher reply')
            self._repair.advance(1, lambda i: answer)
            self._store(self._repair.snapshot(), None)
        return self._repair.advance()
