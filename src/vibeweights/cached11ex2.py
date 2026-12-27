"""One optional, process-local read memo for a trusted EX registry.

All writes and journal verification still belong to ER/EX. No disk cache is
deserialized. The caller must protect the authority and the running process.
"""
from copy import deepcopy
from dataclasses import dataclass, fields, is_dataclass, replace
from hashlib import sha256
import os
from threading import Lock

from .registry11ex import Portfolio, Registry


def _typed(value):
    """Fingerprint exact local types, including fields hidden by repr."""
    kind = type(value)
    if kind in (bytes, str, int, bool, type(None)):
        return value
    if kind is tuple:
        return tuple(_typed(v) for v in value)
    if kind is frozenset:
        return frozenset(_typed(v) for v in value)
    if kind is dict:
        return {_typed(k): _typed(v) for k, v in value.items()}
    if is_dataclass(value):
        return (kind, tuple(_typed(getattr(value, f.name)) for f in fields(value)))
    raise ValueError('unexpected cache or plan type')


def _identity(course):
    # ER checks the current plan digest in _authority. Also distinguish
    # list/tuple changes which have the same JSON but different EX validity.
    plan = (course.seed, course.offers, course.terms, course.cues, course.parents,
            course.keys, course.scope, course.session, course.budget)
    return (os.getpid(), course.path, course.local, course.root,
            sha256(repr(_typed(plan)).encode()).digest())


@dataclass(frozen=True, slots=True)
class _Entry:
    identity: tuple
    journal: bytes
    work: bytes
    view: Portfolio

    def stamp(self):
        # Local integrity check only. Never parse or persist this rendering.
        extra = repr((self.identity, _typed(self.view))).encode()
        digest = sha256(extra)
        for block in (self.journal, self.work):
            digest.update(len(block).to_bytes(8, 'big'))
            digest.update(block)
        return digest.digest(), len(extra) + len(self.journal) + len(self.work)


class Reader:
    """A read-only facade. Limit is a byte budget on the stamped content."""

    def __init__(self, course, *, limit=1 << 20):
        if type(course) is not Registry or type(limit) is not int or not 0 <= limit <= 8 << 20:
            raise ValueError('expected EX registry and bounded cache size')
        self._course = course
        self._limit = limit
        self._pid = os.getpid()
        self._lock = Lock()
        self._entry = self._stamp = None

    def _guard(self):
        if self._pid != os.getpid():
            raise RuntimeError('create a new EX reader in this process')
        return self._lock

    def clear(self):
        with self._guard():
            self._entry = self._stamp = None

    def read(self):
        return self.observe()[0]

    def observe(self):
        """Return (portfolio, path) inside the same authority boundary as EX."""
        with self._guard():
            try:
                with self._course._authority() as (_, raw, tip):
                    return self._read(raw, tip)
            except BaseException:
                self._entry = self._stamp = None
                raise

    def _read(self, raw, tip):
        course = self._course
        identity = _identity(course)
        entry = self._entry
        if (entry is not None and entry.identity == identity and entry.journal == raw
                and entry.view.tip == tip and entry.stamp() == self._stamp):
            repaired = course._sync_work(entry.work)
            return replace(deepcopy(entry.view), repaired=repaired), 'hit'

        self._entry = self._stamp = None
        state, events = course._verified(raw, tip)
        work = course._work_payload(state, events)
        view = state.snapshot(course._sync_work(work))
        if len(raw) + len(work) <= self._limit:
            entry = _Entry(identity, raw, work, deepcopy(view))
            stamp = entry.stamp()
            if stamp[1] <= self._limit:
                self._entry, self._stamp = entry, stamp
                return view, 'verified'
        return view, 'uncached'
