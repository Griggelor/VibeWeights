"""Experimental choice before numerical advice. No change to serving or EK."""
from copy import copy
from dataclasses import replace
from math import isfinite

from .anchor11fo import AnchorInquiry

CHOICES = ('local', 'target', 'part', 'both')


def choose(features, history):
    """Five prior neighbours. The first minimum is the cheapest tie break."""
    def valid(values):
        return (type(values) is list and len(values) == 5 and
                all(type(v) in (int, float) and isfinite(v) and 0 <= v <= 1 for v in values))

    if not valid(features) or len(history) < 5:
        raise ValueError('incomplete forecast')
    distances = []
    for i, (other, costs) in enumerate(history):
        if not valid(other) or len(costs) != 4 or any(
                type(x) is not int or not 0 <= x <= 240 for x in costs):
            raise ValueError('invalid history')
        distances.append((sum(abs(a-b) for a, b in zip(features, other, strict=True)), i))
    nearest = [i for _, i in sorted(distances)[:5]]
    savings = [sum(history[i][1][0]-history[i][1][j] for i in nearest)/5 for j in range(4)]
    limit = 4 if features[1] else 2
    return dict(nearest=nearest, savings=savings, action=CHOICES[max(range(limit), key=savings.__getitem__)])


class Ablation(AnchorInquiry):
    """Drop only the positive length prior, not the paid negative evidence."""

    def __init__(self, seed, offers):
        super().__init__(seed, offers, arm='target')
        self.ranks = dict(steps=0, reordered=0, winner=0)

    def _options(self, hints):
        rejected = {w for w, (label, _) in self._anchors.items()
                    if w in self._word and self._word[w] != label}
        if not rejected or self.suspicions():
            yield from super()._options(hints)
            return
        # EK still excludes the words via _word. Use a disposable view only
        # for enumeration. The actual session owns every charge and update.
        view = copy(self)
        view.initial = replace(self.initial, weights=tuple(
            row for row in self.initial.weights if row[0] not in rejected))
        before = list(super()._options(hints))
        after = list(AnchorInquiry._options(view, hints))
        if [q for q, _ in before] != [q for q, _ in after]:
            raise ArithmeticError('ablation changed eligibility')
        if after and all(q.kind == 'word' for q, _ in after):
            def order(options):
                return [q.item for q, u in sorted(options, key=lambda x: (
                    -x[1]/sum(self.cost(x[0])), x[0].item))]
            a, b = order(before), order(after)
            self.ranks['steps'] += 1
            self.ranks['reordered'] += a != b
            self.ranks['winner'] += a[0] != b[0]
        yield from after
