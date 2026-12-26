"""Local synthetic BL tariff study. No transport or materialized answer cache."""
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3

from .access11bc import display
from .questions11bc import Frame, decide

SOURCES = ('a', 'b', 'check')
MODES = ('local', 'full', 'targeted', 'notes', 'nearest', 'weights', 'static')


def _number(value, maximum):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError('Invalid public number')
    return value


def _profile(key):
    if type(key) is not str or not 1 <= len(key) <= 64 or not key.isascii() or not key.isprintable():
        raise ValueError('Invalid profile key')
    return key


def _fit(rows):
    """OLS, normalized index plus its square. Refit from all surviving evidence."""
    if len(rows) < 3:
        return None
    matrix = [[0.] * 4 for _ in range(3)]
    for x, y in rows:
        t = (x - 32) / 32
        features = [1., t, t*t]
        for k, f in enumerate(features):
            for j, v in enumerate([*features, y]):
                matrix[k][j] += v * f
    for i in range(3):
        pivot = max(range(i, 3), key=lambda k: abs(matrix[k][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        divisor = matrix[i][i]
        matrix[i] = [v / divisor for v in matrix[i]]
        for k in range(3):
            if k != i:
                matrix[k] = [v - matrix[k][i]*u for v, u in zip(matrix[k], matrix[i])]
    return [row[-1] for row in matrix]


def _predict(coeff, x):
    a, b, c = coeff
    t = (x - 32) / 32
    return round(a + t*(b + t*c))


@dataclass(frozen=True)
class Answer:
    # Private in-process provenance, never included in public metrics or questions.
    store: str
    profile: str
    revision: int
    origin: str
    evidence: tuple
    generation: int | None
    threshold: int | None
    value: int
    rendered: str


_SCHEMA = """
CREATE TABLE config(id TEXT, mode TEXT, generation INTEGER, coeff TEXT, evidence TEXT);
CREATE TABLE profile(name TEXT PRIMARY KEY, rev INTEGER, style TEXT);
CREATE TABLE source(name TEXT PRIMARY KEY, rev INTEGER, live INTEGER);
CREATE TABLE lesson({order_key} CHECK(x BETWEEN 0 AND 63),
                    y INTEGER NOT NULL CHECK(y BETWEEN 0 AND 100),
                    teacher TEXT NOT NULL, rev INTEGER NOT NULL, checkrev INTEGER NOT NULL);
"""


class Notebook:
    """One local SQLite authority. Close/reopen, never merge detached snapshots.

    Trusted database and local caller. Revisions protect API accesses, not copies
    of entire files restored by an administrator. A result is usable only while
    current() holds. No saved answers or standalone executable weight exports.
    """
    def __init__(self, path, *, create=None, offline=False):
        uri = Path(path).resolve().as_uri() + ('?mode=ro' if offline else '?mode=rw')
        if create is not None:
            if offline or create not in (*MODES, 'hybrid'):
                raise ValueError('Invalid creation mode')
            Path(path).touch(mode=0o600, exist_ok=False)
        self._offline = offline
        self.db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=3)
        try:
            if create is not None:
                # Hybrid preserves insertion order for the calibration split.
                order_key = ('slot INTEGER PRIMARY KEY, x INTEGER UNIQUE NOT NULL'
                             if create == 'hybrid' else 'x INTEGER PRIMARY KEY')
                schema = _SCHEMA.format(order_key=order_key)
                self.db.executescript('BEGIN IMMEDIATE;' + schema)
                self.db.execute('INSERT INTO config VALUES(hex(randomblob(16)),?,0,NULL,?)',
                                (create, '[]'))
                self.db.executemany('INSERT INTO source VALUES(?,1,1)', [(s,) for s in SOURCES])
                self.db.commit()
            if offline:
                self.db.set_authorizer(
                    lambda op, table, *_: sqlite3.SQLITE_DENY
                    if op == sqlite3.SQLITE_READ and table == 'lesson' else sqlite3.SQLITE_OK)
            [(self._id, self._mode)] = self.db.execute('SELECT id,mode FROM config')
            if self._mode not in (*MODES, 'hybrid'):
                raise ValueError('Unknown mode')
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    @contextmanager
    def _transaction(self, write=False):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            yield

    def _tag(self, key):
        # Store-specific pseudonym for revision tombstones. Not anonymization.
        return hashlib.sha256((self._id + _profile(key)).encode()).hexdigest()

    def set_profile(self, key, style, *, expected):
        """Use None for revocation. Keep a revision tombstone against stale writes."""
        key = self._tag(key)
        _number(expected, 2**62)
        if style is not None and (type(style) is not str or style not in ('json', 'plain')):
            raise ValueError('Invalid style')
        with self._transaction(True):
            row = self.db.execute('SELECT rev FROM profile WHERE name=?', (key,)).fetchone()
            if expected != (row[0] if row else 0):
                raise ValueError('Stale profile')
            self.db.execute('INSERT OR REPLACE INTO profile VALUES(?,?,?)', (key, expected+1, style))

    def _sources(self):
        rows = list(self.db.execute('SELECT name,rev,live FROM source ORDER BY name'))
        if tuple(r[0] for r in rows) != SOURCES:
            raise ValueError('Missing source')
        return {s: rev for s, rev, live in rows if live == 1}

    @staticmethod
    def _pair(x, sources):
        teacher = SOURCES[x % 2]
        if teacher in sources and 'check' in sources:
            return ((teacher, sources[teacher]), ('check', sources['check']))
        return ()

    def _refit(self):
        sources = self._sources()
        rows, evidence = [], set()
        order = 'slot' if self._mode == 'hybrid' else 'x'
        for x, y, teacher, rev, check in self.db.execute('SELECT x,y,teacher,rev,checkrev FROM lesson ORDER BY ' + order):
            deps = self._pair(x, sources)
            if deps != ((teacher, rev), ('check', check)):
                raise ValueError('Stale lesson')
            evidence.update(deps)
            rows.append((x, y))
        fit = _fit(rows) if self._mode in ('weights', 'static') else None
        if self._mode == 'hybrid' and len(rows) >= 16:
            middle = len(rows)//2
            coeff = _fit(rows[:middle])
            errors = [abs(_predict(coeff, x) - y) for x, y in rows[middle:]]
            fit = dict(coeff=coeff, radius=max(errors))
        self.db.execute('UPDATE config SET generation=generation+1, coeff=?, evidence=?',
                        (json.dumps(fit, allow_nan=False) if fit else None, json.dumps(sorted(evidence))))

    def advance(self, source, *, expected, live):
        """Retire a source revision, deleting affected lessons and refitting atomically."""
        if source not in SOURCES or type(live) is not bool:
            raise ValueError('Unknown source or action')
        _number(expected, 2**62)
        with self._transaction(True):
            changed = self.db.execute('UPDATE source SET rev=rev+1, live=? WHERE name=? AND rev=?',
                                      (live, source, expected))
            if changed.rowcount != 1:
                raise ValueError('Stale revision')
            changed = self.db.execute("DELETE FROM lesson WHERE teacher=? OR ?='check'", (source, source))
            if changed.rowcount:
                self._refit()

    def consult(self, x, ask, *, public_quote=None):
        """Fixed public curriculum only. Ask is a local simulator taking JSON bytes.

        Full delegation accepts only the built-in synthetic quote for this index.
        No user basket, style, identifiers, private callback context or free text.
        """
        _number(x, 63)
        if self._offline:
            raise PermissionError("Offline only")
        if self._mode == 'local':
            return None
        full = self._mode == 'full'
        if full != (public_quote is True):
            raise ValueError('Invalid request scope')
        deps = self._pair(x, self._sources())
        if not deps:
            return None
        replies = []
        for source, revision in deps:
            if self._pair(x, self._sources()) != deps:
                return None
            query = dict(source=source, revision=revision, tariff=x,
                         op='quote' if full else 'threshold')
            if full:
                query.update(basket=(37*x+11) % 101, fee=4)
            try:
                raw = ask(json.dumps(query, sort_keys=True, separators=(',', ':')).encode())
                if type(raw) is not bytes or len(raw) > 256:
                    return None
                # Canonical encoding also rejects duplicate fields and bool/int aliasing.
                y = _number(json.loads(raw)['value'], 100)
                if full and y not in (0, 4):
                    return None
                expected = json.dumps(dict(**query, value=y), sort_keys=True, separators=(',', ':'))
                if raw != expected.encode():
                    return None
            except (TimeoutError, PermissionError, ValueError, TypeError, KeyError):
                return None
            replies.append(y)
        if replies[0] != replies[1]:
            return None
        with self._transaction(True):
            if self._pair(x, self._sources()) != deps:
                return None
            if self._mode not in ('full', 'targeted'):
                previous = self.db.execute('SELECT y FROM lesson WHERE x=?', (x,)).fetchone()
                if previous:
                    if previous != (y,):
                        raise ValueError('Conflicting lesson requires source revision')
                else:
                    self.db.execute('INSERT INTO lesson(x,y,teacher,rev,checkrev) VALUES(?,?,?,?,?)', (x, y, *deps[0], deps[1][1]))
                    self._refit()
            return y

    def solve(self, key, x, basket, fee, reader, policy):
        _number(x, 63)
        _number(basket, 100)
        _number(fee, 20)
        frame = Frame('versand', dict(warenwert=basket, porto=fee))
        with self._transaction():
            row = self.db.execute('SELECT rev,style FROM profile WHERE name=?', (self._tag(key),)).fetchone()
            if not row or row[1] is None:
                return None
            revision, style = row
            action = decide(frame, reader, policy)
            origin, deps, generation, cutoff = 'local', (), None, None
            if action['kind'] != 'result':
                if action.get('field') != 'freigrenze' or action.get('to') != 'fachregel':
                    return None
                live = self._sources()
                exact = None
                if self._mode == 'hybrid':
                    exact = self.db.execute('SELECT x,y,teacher,rev,checkrev FROM lesson WHERE x=?', (x,)).fetchone()
                if self._mode in ('weights', 'static') or (self._mode == 'hybrid' and not exact):
                    generation, coeff, evidence = self.db.execute(
                        'SELECT generation,coeff,evidence FROM config').fetchone()
                    if not coeff:
                        return None
                    deps = tuple(map(tuple, json.loads(evidence)))
                    if not deps or any(live.get(s) != rev for s, rev in deps):
                        raise ValueError('Stale weights')
                    model = json.loads(coeff)
                    if self._mode == 'hybrid':
                        cutoff = _predict(model['coeff'], x)
                        radius = model['radius']
                        if cutoff - radius <= basket < cutoff + radius:
                            return None
                    else:
                        cutoff = _predict(model, x)
                    if not 0 <= cutoff <= 100:
                        return None
                    origin = 'estimate' if self._mode == 'hybrid' else 'weights'
                elif self._mode in ('notes', 'nearest', 'hybrid'):
                    note = exact or self.db.execute(
                        'SELECT x,y,teacher,rev,checkrev FROM lesson ORDER BY abs(x-?),x LIMIT 1', (x,)).fetchone()
                    if not note or (self._mode == 'notes' and note[0] != x):
                        return None
                    saved, cutoff, teacher, rev, check = note
                    deps = self._pair(saved, live)
                    if deps != ((teacher, rev), ('check', check)):
                        raise ValueError('Stale note')
                    origin = 'notes' if saved == x else 'nearest'
                    if saved != x:
                        # Adding a closer lesson changes the decision even if the
                        # old source is still live at its original revision.
                        generation, = self.db.execute('SELECT generation FROM config').fetchone()
                else:
                    return None
                action = decide(frame.updated('freigrenze', cutoff), reader, policy)
            value = action['value']
            return Answer(self._id, key, revision, origin, deps, generation,
                          cutoff, value, display(value, style))

    def current(self, key, answer):
        """Revalidate a previously issued private result at the point of reuse."""
        if type(answer) is not Answer or answer.store != self._id or answer.profile != _profile(key):
            return False
        with self._transaction():
            row = self.db.execute('SELECT rev FROM profile WHERE name=? AND style IS NOT NULL',
                                  (self._tag(key),)).fetchone()
            live = self._sources()
            if row != (answer.revision,) or any(live.get(s) != rev for s, rev in answer.evidence):
                return False
            if answer.generation is None:
                return True
            return self.db.execute('SELECT generation FROM config').fetchone() == (answer.generation,)
