"""Grow an EL council only where routed requests lack a supported meaning."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256

from .experts11el import Council
from .world11eh import School


@dataclass(frozen=True, slots=True)
class Need:
    snapshot: str
    world: str
    cue: str
    count: int


@dataclass(frozen=True, slots=True)
class Workshop:
    """Immutable working branch. A trusted host owns the current snapshot.

    Read-only requests never provide labels. A teacher must answer within
    its own revision sequence. Empty rows, including conflicts, are open.
    """
    council: Council

    def __post_init__(self):
        if type(self.council) is not Council:
            raise ValueError('expected expert council')
        school = self.council.school
        live = tuple((w, w) for w in school.router.labels if any(school.matrix(w).data))
        if self.council.wiring != live:
            raise ValueError('assignment disagrees with active evidence')

    @classmethod
    def empty(cls, school):
        if type(school) is not School or school.history:
            raise ValueError('expected untaught specializations')
        return cls(Council(school))

    @property
    def pin(self):
        return sha256(self.council.pack()).hexdigest()

    def survey(self, scope, requests):
        school = self.council.school
        if type(scope) is not str or scope != school.scope:
            raise ValueError('wrong scope')
        heads = dict(self.council.heads)
        demand, unresolved = Counter(), Counter()
        for row in requests:
            if type(row) not in (tuple, list) or len(row) != 2:
                raise ValueError('expected context and requested cue')
            text, cue = row
            if type(cue) is not str or cue not in school.cues:
                raise ValueError('unknown cue')
            world, path = school.router.route(text)
            if world is None:
                unresolved[path] += 1
            elif world not in heads or not any(heads[world].row(cue)):
                demand[world, cue] += 1
        pin = self.pin
        return tuple(Need(pin, w, c, n) for (w, c), n in demand.items()), dict(unresolved)

    def revise(self, snapshot, scope, world, source, cue, revision, term):
        if type(snapshot) is not str or snapshot != self.pin:
            raise ValueError('stale lesson')
        previous = self.council
        new = previous.record(scope, world, source, cue, revision, term)
        live = any(new.school.matrix(world).data)
        active = world in dict(new.wiring)
        if live != active:
            new = new.install(world) if live else new.remove(world)
        return Workshop(new)

    def lesson(self, scope, requests, source, revision, teach, *, select=None):
        """One question per round. The selector only sees aggregate open needs."""
        needs, blocked = self.survey(scope, requests)
        if not needs:
            return self, None, blocked
        need = (min(needs, key=lambda x: (-x.count, x.world, x.cue))
                if select is None else select(needs))
        if not any(n is need for n in needs):
            raise ValueError('unoffered question')
        # Validate source and revision before invoking the teacher.
        self.council.school.record(scope, need.world, source, need.cue, revision, None)
        term = teach(need.world, need.cue)
        return self.revise(need.snapshot, scope, need.world, source, need.cue,
                           revision, term), need, blocked
