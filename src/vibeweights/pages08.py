"""PT08A. Page only the local, atomic corrections of the language classroom.

The validated scope journal is authoritative. Both weight pages and address
indices are disposable. No derived PT05 selectors span page boundaries.
"""
from hashlib import sha256

from .dialogue_learning import require
from .lesson_de import Lesson
from .lesson_weights import WIDTH, canonical
from .link_weights import KINDS, Links
from .scope06s import _active
from .transfer06t import Classroom


def address(q):
    return q.kind, q.world, q.key


class Pages:
    def __init__(self, events, previous=None):
        # Resolve older overrides only after removing retracted events.
        current = {}
        for item in _active(events).values():
            if item["type"] == "local":
                fact = Lesson(**item["fact"])
                require(fact.action == "teach" and fact.kind in KINDS[:8], "atomic facts only")
                current[address(fact)] = fact
        self.directory, self.blocks, self.digests = {}, {}, {}
        grouped = {}
        for key in sorted(current):
            grouped.setdefault(key[0], []).append(current[key])
        for kind, facts in grouped.items():
            for offset in range(0, len(facts), WIDTH):
                chunk = facts[offset:offset+WIDTH]
                location = kind, offset // WIDTH
                digest = sha256(canonical([(f.world, f.key, f.value) for f in chunk])).digest()
                if previous is not None and previous.digests.get(location) == digest:
                    bank = previous.blocks[location]
                else:
                    bank = Links()
                    for fact in chunk:
                        bank = bank.revise(fact)
                self.blocks[location] = bank
                self.digests[location] = digest
                for fact in chunk:
                    self.directory[address(fact)] = location

    def answer(self, q):
        require(q.action == "ask" and q.kind in KINDS[:8] and q.value is None, "atomic query only")
        location = self.directory.get(address(q))
        if location is None:
            return None
        value = self.blocks[location].answer(q)
        require(value is not None, "missing local weights")
        return value


class PagedClassroom(Classroom):
    """Separate format so an older reader cannot open a larger session."""
    format_tag = "PT08A-1"
    _cache = None

    def _material(self, events):
        # Always derive visibility from the supplied events, even after an
        # aborted write. Only identical groups of facts can reuse a block.
        self._cache = Pages(events, self._cache)
        return self._cache
