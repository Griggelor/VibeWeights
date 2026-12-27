"""One ER journal for offline lessons and host-authorized EU evidence.

The host owns selection, source versions and truthful ES dependencies.
The cache's council is the ER parent. Serve through read().branch.ask.
"""
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import combinations
import re

from .discovery11eq import Branch
from .durable11er import Course, Snapshot, _Replay, _hash, _pack
from .origins11es import ancestry
from .portfolio11eu import assemble
from .retention11eq3 import _LIMIT
from .tensor11cn import parse_json


@dataclass(frozen=True, slots=True)
class Selection:
    base: str
    revision: int
    parent: str
    pin: str
    replaces: str | None


@dataclass(frozen=True, slots=True)
class Portfolio(Snapshot):
    parent_revision: int
    selection: Selection | None
    members: tuple
    branch: Branch


class _RegistryReplay(_Replay):
    def __init__(self, course):
        super().__init__(course)
        self.generations.update(dict.fromkeys(course.parents, 1))
        self.parent_revision = 0
        self.selection = None
        self.members = {}
        self.retired = set()
        self.branch = assemble(self.workshop, (), ())
        self.lineage = ancestry(course.parents, tuple(course.keys))

    def _join(self, added=None):
        self.branch = assemble(self.workshop, tuple(self.members.values()), tuple(self.members))
        # Two competing foreign heads can hide a wrong answer by abstaining.
        # Check each new pair in isolation, including during correction.
        # Existing pairs already passed when the later member was admitted.
        if added is not None and len(self.members) > 2:
            for pin, raw in self.members.items():
                if pin != added:
                    assemble(self.workshop, (raw, self.members[added]), (pin, added))
        # EU has verified every row. Count an origin once per receipt and
        # require independence both within teaching and across validation.
        self.dependencies = {}
        for pin, raw in self.members.items():
            data = parse_json(raw)
            origins = {row[3] for row in data['training'] + data['checks']}
            paths = [set(self.lineage[name]) for name in sorted(origins)]
            if any(a & b for a, b in combinations(paths, 2)):
                raise ValueError('shared ancestry')
            self.dependencies[pin] = set.union(*paths)

    def _remove(self, pins):
        for pin in pins:
            del self.members[pin]
            self.retired.add(pin)
        self._join()

    def _replace(self, teacher, generation):
        # A named upstream teacher can feed several independent receipts.
        super()._replace(teacher, generation)
        for name in sorted(self.lineage):
            if name != teacher and teacher in self.lineage[name]:
                super()._replace(name, self.generations[name] + 1)
        self.selection = None
        if self.members and self.workshop == self.branch.base:
            affected = [p for p, path in self.dependencies.items() if teacher in path]
            if affected:
                self._remove(affected)

    def _change(self, op, expected, *args):
        if type(expected) is not int or expected != self.revision:
            raise ValueError('stale revision')
        if self.pending:
            raise ValueError('pending lesson')
        if op == 'select':
            pin, replaces = args
            if (self.selection or type(pin) is not str or not re.fullmatch('[a-f0-9]{64}', pin)
                    or pin in self.members or pin in self.retired
                    or replaces is not None and (type(replaces) is not str or replaces not in self.members)):
                raise ValueError('invalid selection')
            self.selection = Selection(self.tip, self.revision + 1, self.workshop.pin, pin, replaces)
        elif op == 'withdraw':
            pin, = args
            if self.selection or type(pin) is not str or pin not in self.members:
                raise ValueError('invalid withdrawal')
            self._remove([pin])
        elif op == 'cancel':
            if self.selection is None:
                raise ValueError('no selection')
            self.selection = None
        else:
            data, body = args
            q = self.selection
            if q is None or _pack(data) != _pack(asdict(q)):
                raise ValueError('stale selection')
            raw = body.encode('ascii')
            if sha256(raw).hexdigest() != q.pin:
                raise ValueError('unapproved receipt')
            if q.replaces:
                self.retired.add(q.replaces)
                del self.members[q.replaces]
            self.members[q.pin] = raw
            self._join(q.pin)
            self.selection = None

    def apply(self, event):
        old = self.workshop
        op, *args = event
        if op in ('reserve', 'redirect') and (type(args[1]) is not str or args[1] not in self.course.keys):
            raise ValueError('unknown teacher')
        if op in ('select', 'withdraw', 'cancel', 'admit'):
            self._change(op, *args)
            self.revision += 1
            self.tip = _hash([self.tip, event])
        else:
            if self.selection and op != 'replace':
                raise ValueError('pending selection')
            super().apply(event)
            if self.workshop != self.branch.base:
                self._remove(list(self.members))
        if self.workshop != old:
            self.parent_revision = self.revision
        self.tip = _hash([self.tip, self.parent_revision, sorted(self.members),
                          asdict(self.selection) if self.selection else None,
                          self.branch.active.pin, [sorted(p) for p in self.branch.denied]])

    def snapshot(self, repaired):
        s = super().snapshot(repaired)
        return Portfolio(s.revision, s.tip, s.generations, s.pending, s.council, s.dialogue,
                         s.charges, s.sent, s.received, s.repaired, self.parent_revision,
                         self.selection, tuple(sorted(self.members)), self.branch)


class Registry(Course):
    replay_type = _RegistryReplay

    def __init__(self, *args, parents, **kwargs):
        if type(parents) is not dict:
            raise ValueError('expected dependency graph')
        ancestry(parents, tuple(parents))
        self.parents = parents.copy()
        super().__init__(*args, **kwargs)
        ancestry(self.parents, tuple(self.keys))

    def _plan(self):
        return _hash(['vw-ex-1', super()._plan(), self.parents])

    def select(self, revision, pin, *, replaces=None):
        """Trusted host authorizes this exact receipt at the current revision."""
        return self._run(['select', revision, pin, replaces]).selection

    def admit(self, selection, raw):
        if type(selection) is not Selection or type(raw) is not bytes or len(raw) > _LIMIT:
            raise ValueError('invalid delivery')
        return self._run(['admit', selection.revision, asdict(selection), raw.decode('ascii')])

    def cancel(self, revision):
        return self._run(['cancel', revision])

    def withdraw(self, revision, pin):
        return self._run(['withdraw', revision, pin])
