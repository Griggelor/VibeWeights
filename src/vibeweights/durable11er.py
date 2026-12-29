"""Small offline EK/EO courses. The host owns the separate SQLite journal.

The replaceable working directory alone never establishes freshness. All reads
and writes serialize at the journal, including retries after losing a response.
"""
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import hmac
import json
import os
import stat
from uuid import uuid4
from pathlib import Path
import sqlite3

from .demand11eo import Workshop
from .experts11el import Council
from .inquiry11ek import Inquiry
from .world11eh import School


def _pack(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _hash(value):
    return sha256(_pack(value)).hexdigest()


@dataclass(frozen=True, slots=True)
class Request:
    base: str
    revision: int
    teacher: str
    generation: int
    kind: str
    item: str
    hypothesis: str | None


def sign(secret, request, answer):
    if type(request) is not Request or type(answer) not in (str, bool):
        raise ValueError('invalid request or answer')
    return hmac.digest(secret, _pack(['vw-er-1', asdict(request), answer]), 'sha256')


@dataclass(frozen=True, slots=True)
class Snapshot:
    revision: int
    tip: str
    generations: tuple
    pending: Request | None
    council: Council
    dialogue: tuple
    charges: tuple
    sent: int
    received: int
    repaired: bool

    @property
    def used(self):
        return sum(n for _, n in self.charges)


class _Replay:
    """Recreate reservations by asking EK itself, including its identity check."""

    def __init__(self, course):
        self.course = course
        self.revision = self.sent = self.received = 0
        self.tip = course.root
        self.generations = dict.fromkeys(course.keys, 1)
        self.charges = dict.fromkeys(course.keys, 0)
        self.ek = []
        self.pending = self.question = None
        self.dialogue = course.inquiry()
        self.workshop = Workshop.empty(School(course.scope, self.dialogue.router,
                                              course.terms, course.cues, tuple(sorted(course.keys))))

    def _router(self):
        old = self.workshop.council
        self.workshop = Workshop(replace(old, school=replace(old.school, router=self.dialogue.router)))

    def _reserve(self, kind):
        if self.pending is not None or sum(self.charges.values()) >= self.course.budget:
            raise ValueError('pending request or budget exhausted')
        if kind == 'ek':
            q = self.dialogue.next_question()
            if q is None:
                raise ValueError('no EK question')
            self.question = q
            return q.kind, q.item, q.hypothesis
        if kind != 'eo':
            raise ValueError('expected ek or eo')
        c = self.course
        needs, _ = self.workshop.survey(c.scope, ((s, k) for s in c.offers for k in c.cues))
        if not needs:
            raise ValueError('no EO question')
        need = min(needs, key=lambda n: (-n.count, n.world, n.cue))
        return 'role', need.world, need.cue

    def _accept(self, data, answer, mac):
        q = self.pending
        if q is None or _pack(data) != _pack(asdict(q)):
            raise ValueError('stale request')
        if not hmac.compare_digest(sign(self.course.keys[q.teacher], q, answer).hex(), mac):
            raise ValueError('invalid signature')
        if q.kind == 'role':
            w = self.workshop
            self.workshop = w.revise(w.pin, self.course.scope, q.item, q.teacher,
                                     q.hypothesis, q.revision, answer)
        else:
            self.dialogue.answer(self.question, answer)
            receipt = self.dialogue.log[-1]
            self.sent += receipt.sent
            self.received += receipt.received
            self.ek.append((q.teacher, receipt))
            self._router()
        self.charges[q.teacher] += 1
        self.pending = self.question = None

    def _replace(self, teacher, generation):
        if type(generation) is not int or generation <= self.generations[teacher]:
            raise ValueError('stale source generation')
        self.generations[teacher] = generation
        self.pending = self.question = None
        previous, self.ek = self.ek, []
        self.dialogue = self.course.inquiry()
        for owner, receipt in previous:
            if owner == teacher:
                break  # The entire suffix depended on the withdrawn dialogue.
            q = self.dialogue.next_question()
            if q != receipt.question:
                raise ValueError('changed dialogue prefix')
            self.dialogue.answer(q, receipt.answer)
            self.ek.append((owner, receipt))
        # EO confirms an explicit (world, cue), independent of how it was selected.
        old = self.workshop.council.school
        w = Workshop.empty(replace(old, router=self.dialogue.router, history=()))
        for world, owner, cue, rev, term in old.history:
            if owner != teacher:
                w = w.revise(w.pin, old.scope, world, owner, cue, rev, term)
        self.workshop = w

    def apply(self, event):
        op, *args = event
        if op == 'submit':
            self._accept(*args)
        else:
            expected, teacher, arg = args
            if type(expected) is not int or expected != self.revision:
                raise ValueError('stale revision')
            if type(teacher) is not str or teacher not in self.generations:
                raise ValueError('unknown teacher')
            if op == 'replace':
                self._replace(teacher, arg)
            else:
                if op == 'reserve':
                    fields = self._reserve(arg)
                elif op == 'redirect' and self.pending and teacher != self.pending.teacher:
                    q = self.pending
                    fields = q.kind, q.item, q.hypothesis
                else:
                    raise ValueError('invalid transition')
                self.pending = Request(self.tip, self.revision+1, teacher,
                                       self.generations[teacher], *fields)
        self.revision += 1
        self.tip = _hash([self.tip, event, self.workshop.pin,
                          asdict(self.pending) if self.pending else None,
                          self.sent, self.received])

    def snapshot(self, repaired):
        return Snapshot(self.revision, self.tip, tuple(sorted(self.generations.items())),
                        self.pending, self.workshop.council, tuple(self.ek),
                        tuple(sorted(self.charges.items())), self.sent, self.received, repaired)


class Course:
    """One trusted database per unique session. The caller owns both locations."""

    def __init__(self, authority, local, *, session, scope, seed, offers, terms, cues,
                 teachers, budget):
        self.path = Path(authority).resolve()
        self.local = Path(local).absolute()
        self._locations()
        if any(isinstance(v, (str, bytes)) for v in (seed, offers, terms, cues)):
            raise ValueError('expected collections of teaching data')
        seed = tuple(seed)
        if any(type(row) not in (tuple, list) for row in seed):
            raise ValueError('expected seed rows')
        if (type(session) is not str or not session or type(budget) is not int
                or not 0 <= budget <= 4096 or type(teachers) is not dict
                or not 2 <= len(teachers) <= 128
                or any(type(t) is not str or type(k) is not bytes or len(k) != 32
                       for t, k in teachers.items())
                or len(set(teachers.values())) != len(teachers)):
            raise ValueError('invalid authority or plan')
        self.keys = teachers.copy()
        self.scope, self.budget = scope, budget
        self.seed = tuple(tuple(row) for row in seed)
        self.offers, self.terms, self.cues = tuple(offers), tuple(terms), tuple(cues)
        self.session = session
        self.root = self._plan()
        _Replay(self)

    def _locations(self):
        if ('..' in self.local.parts or self.path.is_relative_to(self.local)
                or self.local.is_relative_to(self.path)
                or any(p.is_symlink() or getattr(p, 'is_junction', lambda: False)()
                       for p in (*reversed(self.local.parents), self.local))):
            raise ValueError('unsafe working directory')

    @contextmanager
    def _directory(self):
        # Anchor every POSIX lookup to its parent, including the final rename.
        self._locations()
        if os.name != 'posix':
            self.local.mkdir(mode=0o700, exist_ok=True)
            self._locations()
            yield None
            return
        flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
        fd = os.open(self.local.anchor, flags)
        try:
            for i, part in enumerate(self.local.parts[1:], 2):
                if i == len(self.local.parts):
                    try:
                        os.mkdir(part, mode=0o700, dir_fd=fd)
                    except FileExistsError:
                        pass
                child = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd
        finally:
            os.close(fd)

    def _plan(self):
        return _hash(['vw-er-1', self.session, self.scope, self.seed, self.offers, self.terms,
                      self.cues, self.budget, {t: sha256(k).hexdigest() for t, k in self.keys.items()}])

    def inquiry(self):
        return Inquiry(self.seed, self.offers, confirm=True)

    def _open(self):
        return sqlite3.connect(self.path.as_uri()+'?mode=rw', uri=True, timeout=15)

    def create(self):
        self._locations()
        self.path.touch(mode=0o600, exist_ok=False)
        with closing(self._open()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE course(id INTEGER PRIMARY KEY CHECK(id=1), raw BLOB, tip TEXT)')
            db.execute('INSERT INTO course VALUES(1,?,?)', (_pack([]), self.root))
        return self.read()

    def _work_payload(self, state, events):
        return _pack(dict(root=self.root, revision=state.revision, tip=state.tip, events=events,
                          pending=asdict(state.pending) if state.pending else None,
                          council=json.loads(state.workshop.council.pack())))

    def _cache(self, state, events):
        return self._sync_work(self._work_payload(state, events))

    def _sync_work(self, raw):
        with self._directory() as fd:
            prefix = Path() if fd is not None else self.local
            path = prefix/'course11er.json'
            data = None
            for entry in (path, prefix/'course11er.new'):
                try:
                    info = os.stat(entry, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError('unsafe cache entry')
                if entry == path:
                    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
                    with os.fdopen(os.open(path, flags, dir_fd=fd), 'rb') as f:
                        data = f.read(len(raw)+1)
                    if data.startswith(b'SQLite format 3\x00'):
                        raise ValueError('database at cache path')
            if data == raw:
                return False
            # Do not unlink a pre-existing temporary file belonging to another writer.
            temp = prefix/('course11er.'+uuid4().hex+'.new')
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0)
            out = os.open(temp, flags, mode=0o600, dir_fd=fd)
            try:
                with os.fdopen(out, 'wb') as f:
                    f.write(raw)
                os.replace(temp, path, src_dir_fd=fd, dst_dir_fd=fd)
            except BaseException:
                os.unlink(temp, dir_fd=fd)
                raise
            return True

    replay_type = _Replay

    @contextmanager
    def _authority(self):
        if self.root != self._plan():
            raise ValueError('changed plan')
        with closing(self._open()) as db, db:
            db.execute('PRAGMA synchronous=FULL')
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT raw,tip FROM course WHERE id=1').fetchone()
            if row is None:
                raise ValueError('missing authority')
            yield db, *row

    def _verified(self, raw, tip):
        if type(raw) is not bytes or type(tip) is not str:
            raise ValueError('damaged journal row')
        events = json.loads(raw)
        if (type(events) is not list or raw != _pack(events)
                or any(type(e) is not list or not e or type(e[0]) is not str
                       or not e[0] or e[0] in ('reserve', 'submit', 'redirect', 'replace')
                       and len(e) != 4 for e in events)):
            raise ValueError('damaged journal format')
        state = self.replay_type(self)
        for item in events:
            try:
                state.apply(item)
            except (TypeError, AttributeError) as exc:
                # The event codec belongs to the replay implementation. Preserve
                # the cause but expose one input error for malformed field types.
                raise ValueError('damaged journal event') from exc
        if state.tip != tip:
            raise ValueError('changed plan or damaged journal')
        return state, events

    @staticmethod
    def _check_record(db, raw, tip):
        # Check after the last SQL write. A subsequent assessment can have
        # side effects even if the course update itself was successful.
        if db.execute('SELECT raw,tip FROM course WHERE id=1').fetchone() != (raw, tip):
            raise ValueError('course journal differs from expected revision')

    def _run(self, event=None):
        with self._authority() as (db, raw, tip):
            state, events = self._verified(raw, tip)
            repaired = self._cache(state, events)
            if event is None:
                return state.snapshot(repaired)
            if event[0] == 'submit' and events and _pack(events[-1]) == _pack(event):
                return False
            state.apply(event)
            events.append(event)
            raw = _pack(events)
            db.execute('UPDATE course SET raw=?,tip=? WHERE id=1', (raw, state.tip))
            self._check_record(db, raw, state.tip)
            self._cache(state, events)
            db.commit()
            return True if event[0] == 'submit' else state.snapshot(repaired)

    def read(self):
        return self._run()

    def reserve(self, revision, teacher, kind):
        return self._run(['reserve', revision, teacher, kind]).pending

    def redirect(self, revision, teacher):
        return self._run(['redirect', revision, teacher, None]).pending

    def replace_source(self, revision, teacher, generation):
        return self._run(['replace', revision, teacher, generation])

    def submit(self, request, answer, mac):
        if type(request) is not Request or type(mac) is not bytes:
            raise ValueError('invalid submission')
        return self._run(['submit', asdict(request), answer, mac.hex()])
