"""Experimental two-context birth and merge operator, with delayed joint feedback."""
from dataclasses import dataclass, replace
import json

from .specialists11gh import Expert, Team, dot, name, pin, vector, wire


def _context(c):
    if type(c) is not int or c not in (0, 1):
        raise ValueError('invalid branch')
    return c


def _row(e):
    return e.source, e.origin, e.weights


def _load(entry):
    source, origin, raw = entry
    return Expert(source, origin, tuple((w, tuple(v)) for w, v in raw))


@dataclass(frozen=True, slots=True)
class Family:
    source: str
    left: Expert
    right: Expert

    def __post_init__(self):
        name(self.source)
        if (type(self.left) is not Expert or type(self.right) is not Expert
                or self.left.origin != self.source or self.right.origin != self.source
                or self.left.source == self.right.source or self.source in (self.left.source, self.right.source)
                or [(w, len(v)) for w, v in self.left.weights] != [(w, len(v)) for w, v in self.right.weights]):
            raise ValueError('incompatible siblings')

    @classmethod
    def birth(cls, source, lessons):
        buckets = [[], []]
        for word, context, x, outcome in lessons:
            buckets[_context(context)].append((word, x, outcome))
        return cls(source, *(Expert.train(f'{source}/{i}', source, group)
                             for i, group in enumerate(buckets)))

    def merged(self):
        values = {w: tuple(x+y for x, y in zip(v, b, strict=True))
                  for (w, v), (_, b) in zip(self.left.weights, self.right.weights, strict=True)}
        return Expert.build(self.source, self.source, values)

    def serve(self, context, separate):
        child = (self.left, self.right)[_context(context)]
        joint = self.merged()
        return Expert.build(self.source, self.source,
                            {w: v if (self.source, w) in separate else dict(joint.weights)[w]
                             for w, v in child.weights})


@dataclass(frozen=True, slots=True)
class Forum:
    owner: str
    families: tuple
    local: Family
    split: tuple = ()
    generation: int = 0

    def __post_init__(self):
        name(self.owner)
        if (type(self.families) is not tuple or not self.families or type(self.local) is not Family
                or any(type(f) is not Family for f in self.families)
                or type(self.generation) is not int or self.generation < 0):
            raise ValueError('invalid forum')
        ids = [v for f in (self.local, *self.families) for v in (f.source, f.left.source, f.right.source)]
        if len(set(ids)) != len(ids) or list(self.families) != sorted(self.families, key=lambda f: f.source):
            raise ValueError('ambiguous family')
        if type(self.split) is not tuple or any(type(p) is not tuple or len(p) != 2 or
                (name(p[0]), name(p[1])) not in self.keys() for p in self.split):
            raise ValueError('unknown branch')
        if self.split != tuple(sorted(set(self.split))):
            raise ValueError('repeated or unordered branch')
        Team.build(self.owner, (f.merged() for f in self.families), self.local.merged())

    def keys(self):
        return tuple((f.source, w) for f in self.families for w, _ in f.left.weights)

    def coefficients(self):
        cells = {}
        for context in (0, 1):
            own = (self.local.left, self.local.right)[context]
            team = Team.build(self.owner, [f.serve(context, self.split) for f in self.families], own)
            for word, _ in own.weights:
                cells[word, context] = team.coefficients(word)
        return cells

    def solve(self, tasks):
        if type(tasks) is not tuple or not tasks:
            raise ValueError('expected closed tasks')
        cells = self.coefficients()
        result = []
        for record in tasks:
            if type(record) is not tuple or len(record) != 3:
                raise ValueError('malformed task')
            w, context, x = record
            key = name(w), _context(context)
            if key not in cells:
                raise ValueError('unknown task')
            result.append(int(dot(cells[key], vector(x)) < 0))
        return tuple(result)

    def propose(self, tasks):
        actions = self.solve(tasks)
        if len(actions) % 2 or any(a[0] == b[0] for a, b in zip(tasks[::2], tasks[1::2], strict=True)):
            raise ValueError('expected pairs of different activities')
        return actions, pin(wire([pin(self.pack()), tasks, actions]))

    def settle(self, tasks, answers, observed, expected):
        """Compare two forms of each member while all other choices stay fixed."""
        actions, current = self.propose(tasks)
        if (current != expected or type(answers) is not tuple or any(type(v) is not int for v in answers)
                or answers != actions or type(observed) is not tuple or len(observed) != len(actions)
                or any(type(v) is not bool for v in observed)):
            raise ValueError('invalid delayed evidence')
        labels = [a if ok else 1-a for a, ok in zip(actions, observed, strict=True)]
        joint, single, deltas = set(self.split), set(self.split), []
        for family in self.families:
            parent = family.merged()
            # Test a single line at a time against the frozen baseline.
            switched = tuple(sorted(set(self.split).symmetric_difference(
                (family.source, w) for w, _ in family.left.weights)))
            alternate = replace(self, split=switched).solve(tasks)
            for word, _ in parent.weights:
                key = family.source, word
                advantage = solo = 0
                for i, (activity, c, x) in enumerate(tasks):
                    if activity != word:
                        continue
                    yes, no = ((actions[i], alternate[i]) if key in self.split else (alternate[i], actions[i]))
                    if observed[i ^ 1]:
                        advantage += (yes == labels[i]) - (no == labels[i])
                    child = (family.left, family.right)[c]
                    solo += ((child.score(word, x) < 0) == labels[i]) - ((parent.score(word, x) < 0) == labels[i])
                for bucket, d in ((joint, advantage), (single, solo)):
                    if d > 0:
                        bucket.add(key)
                    if d < 0:
                        bucket.discard(key)
                deltas.append((advantage, solo))
        def updated(keys):
            return replace(self, generation=self.generation+1, split=tuple(sorted(keys)))
        return updated(joint), updated(single), tuple(deltas)

    def pack(self):
        return wire(['gj-1', self.owner, [(f.source, _row(f.left), _row(f.right)) for f in self.families],
                     (self.local.source, _row(self.local.left), _row(self.local.right)), self.split, self.generation])

    @classmethod
    def restore(cls, raw, expected):
        if type(raw) is not bytes or pin(raw) != expected:
            raise ValueError('unconfirmed forum')
        try:
            _, owner, entries, local, split, generation = json.loads(raw)
            result = cls(owner, tuple(Family(k, _load(a), _load(b)) for k, a, b in entries),
                         Family(local[0], _load(local[1]), _load(local[2])), tuple(map(tuple, split)), generation)
        except (ValueError, TypeError, IndexError, KeyError) as err:
            raise ValueError('invalid forum') from err
        if result.pack() != raw:
            raise ValueError('noncanonical forum')
        return result
