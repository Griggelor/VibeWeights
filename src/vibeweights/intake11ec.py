"""Opt-in intake for one three-person report in the DU controlled language.

Names must be capitalized and registered. Initial function words are reserved
in that position. This is a closed input contract, not entity recognition.
"""
from dataclasses import dataclass, replace

from .reader11dm import _HAZARDS
from .triad11du import Bound, _name


_START = frozenset("""
    A An The It Only Even Right Today Yesterday Tomorrow
    After At Before Beside By During For From Given In Near Of On Under Until
    When While With
""".split())


@dataclass(frozen=True, slots=True)
class Intake:
    bound: Bound

    def __post_init__(self):
        if type(self.bound) is not Bound:
            raise ValueError('expected a registered three-person reader')

    @property
    def reader(self):
        return self.bound.reader

    def route(self, text, names):
        if (type(text) is not str or type(names) is not tuple or len(names) != 2
                or not all(map(_name, names)) or names[0] == names[1]):
            return None, 'invalid'
        words = text.split(' ')
        present = self.bound.registry.intersection(words)
        if (not present.issuperset(names) or len(present) not in (2, 3)
                or 'Anonymous' in words):
            return None, 'invalid'
        # Bound accepts an arbitrary capitalized first token. Check it before
        # any article or title can disappear in the anonymous substitution.
        for i, word in enumerate(words):
            if word.lower() in _HAZARDS:
                return None, 'operator'
            if word not in present and not word.islower() and (i or word not in _START):
                return None, 'invalid'

        titles = [i for i, word in enumerate(words) if word in self.bound.occupations]
        # Direct assignments are evidence against an anonymous third person.
        # With three names a free title could instead introduce a fourth.
        declared = set()
        for i in titles:
            j = i-1 if i and words[i-1] in ('a', 'an', 'the') else i
            if j >= 2 and words[j-1] in ('is', 'as') and words[j-2] in present:
                declared.add(words[i])
        if len(present) == 2:
            if len(titles) != 1 or declared:
                return None, 'invalid'
            observer, route = self.bound, 'anonymous'
        else:
            if any(words[i] not in declared for i in titles):
                return None, 'invalid'
            observer, route = replace(self.bound, occupations=frozenset()), 'named'
        event, reason = observer.route(text, names)
        return event, route if event is not None else reason

    def discover(self, text, names):
        return self.route(text, names)[0]
