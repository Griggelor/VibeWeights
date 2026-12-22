"""Online, label-driven selection among archived rule votes.

Each observation scores a bounded shortlist per head.  Scores are exponential
moving accuracies updated only when a candidate is evaluated; they are not
estimates of an unobserved candidate's current accuracy.  Exploration revisits
all available candidates indefinitely.  No case metadata is consumed.
"""


def _key(rule):
    return (rule is not None, -1 if rule is None else rule)


def _rules(pair, name):
    if len(pair) != 2 or any(x is not None and (not isinstance(x, int) or isinstance(x, bool)) for x in pair):
        raise ValueError(f'{name} must contain two rule ids')
    return list(pair)


def _votes(votes):
    if len(votes) != 2:
        raise ValueError('votes must contain two heads')
    result = []
    for head in votes:
        if not isinstance(head, dict) or any(
            (k is not None and (not isinstance(k, int) or isinstance(k, bool))) or v not in (0, 1)
            for k, v in head.items()
        ):
            raise ValueError('invalid votes')
        result.append(dict(head))
    return result


class Controller:
    """Select rules using confirmed labels, without time or subject metadata.

    ``budget`` counts candidates per head per observed case, incumbent included.
    Full mode evaluates all available candidates. Adaptive reserves half of its
    remaining slots for round-robin exploration; random uses a reproducible
    pseudo-random sample. Prediction must precede each observation. An alarm
    signals an accuracy drop in a selected rule, not a known switch boundary.
    """

    min_samples = 3
    gain = .08

    def __init__(self, current, entry, mode='adaptive', budget=6):
        self._choices = _rules(current, 'current')
        self.entry = _rules(entry, 'entry')
        if mode not in ('adaptive', 'random', 'full'):
            raise ValueError('invalid mode')
        if not isinstance(budget, int) or isinstance(budget, bool) or budget < 1:
            raise ValueError('budget must be a positive integer')
        self.mode, self.budget = mode, budget
        self._scores = [{}, {}]
        self._cursor = [0, 0]
        self._rng = 0x13579BDF
        self._fast = [.5, .5]
        self._slow = [.5, .5]
        self._seen = [0, 0]
        self._cooldown = [0, 0]
        self._pending = None

    @property
    def choices(self):
        return tuple(self._choices)

    def predict(self, votes):
        if self._pending is not None:
            raise ValueError('observe the preceding prediction first')
        votes = _votes(votes)
        if any(self._choices[j] not in votes[j] for j in range(2)):
            raise ValueError('selected rule is missing from votes')
        self._pending = votes
        return tuple(votes[j][self._choices[j]] for j in range(2))

    def _shortlist(self, head, candidates):
        candidates = sorted(candidates, key=_key)
        incumbent = self._choices[head]
        limit = len(candidates) if self.mode == 'full' else min(self.budget, len(candidates))
        chosen = [incumbent]
        remaining = [r for r in candidates if r != incumbent]
        if self.mode == 'full':
            return chosen + remaining
        if self.mode == 'random':
            # Fisher-Yates: the LCG state is serialized with the controller.
            for i in range(len(remaining) - 1, 0, -1):
                self._rng = (1664525 * self._rng + 1013904223) & 0xffffffff
                k = self._rng % (i + 1)
                remaining[i], remaining[k] = remaining[k], remaining[i]
            return chosen + remaining[:limit - 1]
        slots = limit - 1
        explore = (slots + 1) // 2
        exploit = slots - explore
        ranked = sorted(remaining, key=lambda r: (-self._scores[head].get(r, [.5, 0])[0], _key(r)))
        if self.entry[head] in remaining and exploit:
            chosen.append(self.entry[head])
            exploit -= 1
        for rule in ranked:
            if exploit == 0:
                break
            if rule not in chosen:
                chosen.append(rule)
                exploit -= 1
        # Advance through the complete archive even when exploitation changes.
        pos = self._cursor[head] % len(candidates)
        while len(chosen) < limit:
            rule = candidates[pos]
            pos = (pos + 1) % len(candidates)
            if rule not in chosen:
                chosen.append(rule)
        self._cursor[head] = pos
        return chosen

    def observe(self, votes, labels):
        votes = _votes(votes)
        if self._pending is None or votes != self._pending:
            raise ValueError('votes must match the preceding prediction')
        if len(labels) != 2 or any(y not in (0, 1) for y in labels):
            raise ValueError('labels must contain two binary values')
        alarm = changed = False
        evaluated = 0
        for j in range(2):
            selected = self._choices[j]
            success = int(votes[j][selected] == labels[j])
            self._fast[j] = .8 * self._fast[j] + .2 * success
            self._slow[j] = .98 * self._slow[j] + .02 * success
            self._seen[j] += 1
            self._cooldown[j] = max(0, self._cooldown[j] - 1)
            if self._seen[j] >= 12 and self._cooldown[j] == 0 and self._slow[j] - self._fast[j] > .22:
                alarm = True
                self._cooldown[j] = 12
            shortlist = self._shortlist(j, votes[j])
            evaluated += len(shortlist)
            for rule in shortlist:
                score, count = self._scores[j].get(rule, [.5, 0])
                score = .85 * score + .15 * int(votes[j][rule] == labels[j])
                self._scores[j][rule] = [score, count + 1]
            base = self._scores[j][selected][0]
            eligible = [r for r in shortlist if self._scores[j][r][1] >= self.min_samples]
            best = max(eligible, key=lambda r: self._scores[j][r][0], default=selected)
            if best != selected and self._scores[j][best][0] > base + self.gain:
                self._choices[j] = best
                changed = True
        self._pending = None
        return {'alarm': alarm, 'changed': changed, 'evaluated': evaluated}

    def state(self):
        """Return a JSON-safe, independent snapshot, including pending votes."""
        return {'current': list(self._choices), 'entry': list(self.entry), 'mode': self.mode,
                'budget': self.budget,
                'scores': [[[r, *v] for r, v in sorted(head.items(), key=lambda x: _key(x[0]))] for head in self._scores],
                'cursor': list(self._cursor), 'rng': self._rng, 'fast': list(self._fast),
                'slow': list(self._slow), 'seen': list(self._seen), 'cooldown': list(self._cooldown),
                'pending': None if self._pending is None else
                [[[r, v] for r, v in sorted(head.items(), key=lambda x: _key(x[0]))] for head in self._pending]}

    @classmethod
    def restore(cls, state):
        obj = cls(state['current'], state['entry'], state['mode'], state['budget'])
        obj._scores = [{r: [score, count] for r, score, count in head} for head in state['scores']]
        obj._cursor, obj._rng = list(state['cursor']), state['rng']
        obj._fast, obj._slow = list(state['fast']), list(state['slow'])
        obj._seen, obj._cooldown = list(state['seen']), list(state['cooldown'])
        obj._pending = None if state['pending'] is None else [dict(head) for head in state['pending']]
        return obj


class Familiarity:
    """Compare recent unlabelled vote frequencies with previously observed contexts.

    Context ids are local, created on demand. A match can reinvite a former
    selection into the shortlist. Only observed scores can switch the incumbent.
    """
    def __init__(self, window=12, threshold=.155):
        self.window, self.threshold = window, threshold
        self.buffer = []
        self.prototypes = []
        self.visits = []
        self.picks = []
        self.active = None

    def observe(self, votes, choices):
        row = [v[k] for v in votes for k in sorted(v, key=_key)]
        self.buffer.append(row)
        if len(self.buffer) < self.window:
            return False
        feature = [sum(col)/self.window for col in zip(*self.buffer, strict=True)]
        self.buffer = []
        distances = [sum(abs(a-b) for a, b in zip(feature, saved, strict=True))/len(row)
                     for saved in self.prototypes]
        known = distances and min(distances) <= self.threshold
        if known:
            index = distances.index(min(distances))
            n = self.visits[index]
            self.prototypes[index] = [(n*a+b)/(n+1)
                                      for a, b in zip(self.prototypes[index], feature)]
            self.visits[index] += 1
        else:
            index = len(self.prototypes)
            self.prototypes.append(feature)
            self.visits.append(1)
            self.picks.append(list(choices))
        revisit = bool(known and self.active != index)
        if not revisit:
            self.picks[index] = list(choices)
        self.active = index
        return revisit


class Patient(Controller):
    min_samples = 6
    gain = .18


class Confirmed(Familiarity):
    def __init__(self):
        super().__init__()
        self.pending = None

    def observe(self, votes, choices):
        if len(self.buffer)+1 < self.window:
            return super().observe(votes, choices)
        previous = self.pending
        revisit = super().observe(votes, choices)
        self.pending = [self.active, self.picks[self.active][:]] if revisit else None
        if previous is not None and previous[0] == self.active:
            self.picks[self.active] = previous[1][:]
            return True
        return False
