"""One local bandit per set of missing fields. No stored examples or oracle labels."""
from dataclasses import dataclass, field
import math


@dataclass
class OutcomePolicy:
    decay: float = .85
    counts: dict = field(default_factory=dict)

    def __post_init__(self):
        if type(self.decay) not in (int, float) or not 0 < self.decay <= 1:
            raise ValueError('decay')

    @staticmethod
    def context(fields):
        names = tuple(sorted(fields))
        if not names or len(set(names)) != len(names) or not all(
                type(name) is str and name.isidentifier() for name in names):
            raise ValueError('fields')
        return names

    def choose(self, fields, rng):
        group = self.context(fields)
        if len(group) == 1:
            return group[0]
        if rng.random() < .10:
            return rng.choice(group)
        history = self.counts.get(group, {})
        def chance(key):
            hits, seen = history.get(key, (0., 0.))
            return (1 + hits) / (2 + seen)
        high = max(map(chance, group))
        return rng.choice([k for k in group if chance(k) == high])

    def observe(self, fields, key, closed):
        group = self.context(fields)
        if key not in group or type(closed) is not bool:
            raise ValueError('feedback')
        history = self.counts.setdefault(group, {})
        # Discount all arms on this context's clock, including the unchosen ones.
        for option in group:
            hits, seen = history.get(option, (0., 0.))
            history[option] = (self.decay * hits + int(key == option and closed),
                               self.decay * seen + int(key == option))

    def export(self):
        return dict(version=1, decay=self.decay,
                    groups=[[list(group), [hist[k] for k in group]]
                            for group, hist in sorted(self.counts.items())])

    @classmethod
    def restore(cls, obj):
        if (not isinstance(obj, dict) or set(obj) != {'version','decay','groups'}
                or type(obj['version']) is not int or obj['version'] != 1
                or not isinstance(obj['groups'], list)):
            raise ValueError('revision')
        result = cls(obj['decay'])
        for fields, rows in obj['groups']:
            group = cls.context(fields)
            if list(group) != fields or group in result.counts:
                raise ValueError('contexts')
            result.counts[group] = {}
            for key, (hits, seen) in zip(group, rows, strict=True):
                if not all(type(v) in (float, int) and math.isfinite(v) for v in (hits,seen)) or not 0 <= hits <= seen:
                    raise ValueError('counters')
                result.counts[group][key] = hits, seen
        return result
