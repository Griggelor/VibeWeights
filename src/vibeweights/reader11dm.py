"""An opt-in dispatch experiment for affirmative, two-person reports.

A proposal remains unverified even after the surface screen. In particular
this reader cannot determine whether a report is true.
"""
from dataclasses import dataclass
import re

from .event11dh import _OPERATORS
from .neighbors11dk import Neighbors
from .roles11dg import RoleReader, _sentence


# Overt language hazards, fixed before examining the independent DM holdout.
# No whitelist of test sentences, people or predicates.
_HAZARDS = _OPERATORS | frozenset("""
    nowhere cannot none doubt doubts denied denies deny false untrue
    unlikely uncertain unclear whether seems apparently reportedly allegedly
    says say said tells told claims claim claimed reports report reported
    heard hears rumor rumour thinks believes suspects assumes imagines
    asks wonders wondered according supposed supposedly perhaps
    either or but instead except fails failed
""".split())


@dataclass(frozen=True)
class Decision:
    event: tuple | None
    path: str
    used: bool = False


def screen(text, names):
    parsed = _sentence(text, names)
    if parsed is None:
        return 'malformed'
    words, _ = parsed
    other = [w.lower() for w in words if w not in names]
    if any(w in _HAZARDS for w in other):
        return 'operator'
    if any(len(w) > 64 for w in other):
        return 'width'
    return None


@dataclass(frozen=True)
class Reader:
    roles: RoleReader
    local: Neighbors
    # Public contract: an optional independent choice(left, right) gives
    # the selected word or None. Lessons use the same local feature space.
    choice: object = None
    lesson: Neighbors | None = None

    def __post_init__(self):
        if (not isinstance(self.roles, RoleReader) or not isinstance(self.local, Neighbors)
                or self.choice is not None and not callable(self.choice)
                or self.lesson is not None and not isinstance(self.lesson, Neighbors)
                or self.choice is not None and self.lesson is not None):
            raise ValueError('incompatible reading paths')

    def read(self, text, names):
        blocked = screen(text, names)
        if blocked:
            return Decision(None, blocked)
        candidates = [w for w in text.split() if re.fullmatch('[a-z]+', w)
                      and w[-1] in self.roles.endings and w not in self.roles.background]
        if len(candidates) not in (1, 2) or len(set(candidates)) != len(candidates):
            return Decision(None, 'arity')
        if len(candidates) == 2 and 'and' in text.lower().split():
            return Decision(None, 'coordination')
        event = self.local.discover(self.roles, text, names)
        if event is not None:
            return Decision(event, 'local')
        if len(candidates) != 2:
            return Decision(None, 'roles')
        if self.lesson is not None:
            return Decision(self.lesson.discover(self.roles, text, names), 'lesson', True)
        if self.choice is None:
            return Decision(None, 'uncertain')
        selected = self.choice(*candidates)
        if selected is None:
            return Decision(None, 'unresolved', True)
        if type(selected) is not str or selected not in candidates:
            raise ValueError('foreign choice')
        return Decision(self.roles.read(text, names, selected), 'word', True)

    def discover(self, text, names):
        return self.read(text, names).event
