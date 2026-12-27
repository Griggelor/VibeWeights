"""Choose open lessons under a price ceiling. No labels enter the planner."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from math import fsum, isfinite

from .corroborate11dn import _name
from .credit11ep import Credit, Review, Trial
from .demand11eo import Need
from .tensor11cn import parse_json


@dataclass(frozen=True, slots=True)
class Offer:
    need: Need
    source: str
    channel: str
    price: int

    def __post_init__(self):
        if (type(self.need) is not Need or type(self.need.count) is not int or
                self.need.count <= 0 or type(self.price) is not int or self.price <= 0):
            raise ValueError('invalid quote')
        for s in (self.source, self.channel, self.need.world, self.need.cue):
            _name(s)

    @property
    def key(self):
        return self.need.world, self.need.cue


def allocate(offers, budget, value, *, snapshot, ratio=False):
    """Choose one subset, never split a lesson or buy a second answer.

    Dynamic programming on reachable expenditures. Canonical ties prefer
    lower cost and then lexicographic item order. The empty plan is legal.
    """
    if (type(budget) is not int or budget < 0 or type(offers) is not tuple
            or type(snapshot) is not str or len(snapshot) != 64
            or any(c not in 'abcdef0123456789' for c in snapshot)
            or any(type(o) is not Offer or o.need.snapshot != snapshot for o in offers)
            or len({o.key for o in offers}) != len(offers)):
        raise ValueError('bad budget, duplicate or stale offer')
    table = {o.key:o for o in offers}
    scored = []
    for key in sorted(table):
        item = table[key]
        score = value(item)
        if type(score) not in (int,float) or not isfinite(score):
            raise ValueError('invalid expected gain')
        if score > 0 and item.price <= budget:
            scored.append((key, item.price, score))
    if ratio:
        chosen = []
        for key, price, _ in sorted(scored, key=lambda x: (-x[2]/x[1],x[0])):
            if price <= budget:
                budget -= price
                chosen.append(table[key])
        return tuple(chosen)
    plans = {0:(0., ())}
    for key, price, score in scored:
        for paid, (result, previous) in tuple(plans.items()):
            total = paid+price
            if total > budget:
                continue
            gain, keys = result+score, previous+(key,)
            incumbent = plans.get(total)
            if incumbent is None or (-gain,keys) < (-incumbent[0],incumbent[1]):
                plans[total] = (gain,keys)
    best = min(plans, key=lambda cost: (-plans[cost][0],cost,plans[cost][1]))
    return tuple(table[key] for key in plans[best][1])


def _period_risks(rounds, teachers, *, shared=True, restart=.05):
    """Posterior predictive risk for a finite sequence of teaching rounds.

    Within an interval the teachers have distinct Beta posteriors. A change
    can affect all sources at once or each independently. Collapse all restart
    branches into one prior at the boundary, then process each observed vote.
    """
    if not 0 < restart < 1:
        raise ValueError('invalid restart probability')
    results = {}
    groups = (teachers,) if shared else ((name,) for name in teachers)
    for names in groups:
        prior = dict.fromkeys(names, (.5, 5.))
        states = [(1., prior.copy())]
        for epoch, observations in enumerate(rounds):
            if epoch:
                states = [(p*(1-restart), d) for p,d in states]
                states.append((restart, prior.copy()))
            for teacher, failed in observations:
                if teacher not in prior:
                    continue
                updated = []
                for p, d in states:
                    bad, total = d[teacher]
                    likelihood = (bad if failed else total-bad)/total
                    d[teacher] = bad+int(failed), total+1
                    updated.append((p*likelihood, d))
                norm = fsum(p for p,_ in updated)
                states = [(p/norm,d) for p,d in updated]
        for name in names:
            posterior = fsum(p*d[name][0]/d[name][1] for p,d in states)
            results[name] = (1-restart)*posterior + restart*.1 if rounds else .1
    return results


class Returns:
    """One vote per used, reviewed lesson. Feedback may replace earlier marks.

    Channel labels come from the request interface. No role meaning or
    future traffic is inferred from the spelling of this round's cue.
    """
    def __init__(self, scope, channels):
        if (type(channels) is not tuple or not channels or
                tuple(sorted(set(_name(x) for x in channels))) != channels):
            raise ValueError('invalid channels')
        self.scope = _name(scope)
        self.channels = channels
        self.credit = Credit(scope)
        self._owners = {}
        self._questions = set()
        self._channels_used = set()
        self._current = {}
        self._visits = []
        self._journal = []

    def register(self, trial, source, channel):
        _name(source)
        if type(trial) is not Trial or trial.epoch != len(self._visits):
            raise ValueError('wrong tuition round')
        question = trial.epoch, trial.world, trial.cue
        slot = trial.epoch, trial.world, _name(channel)
        if (channel not in self.channels or question in self._questions or
                slot in self._channels_used):
            raise ValueError('ambiguous or duplicate purchase')
        self.credit.register(trial)
        self._questions.add(question)
        self._channels_used.add(slot)
        self._owners[trial.key] = source, slot
        self._journal.append(['buy', trial.row(), source, channel])

    def review(self, feedback):
        if (type(feedback) is not Review or feedback.arrived != len(self._visits)
                or feedback.right and feedback.wrong):
            raise ValueError('expected one coherent judgement of a single role')
        if feedback.key not in self._owners:
            raise ValueError('unknown purchase')
        epoch, world, channel = self._owners[feedback.key][1]
        if (epoch >= len(self._visits) or
                feedback.right + feedback.wrong != self._visits[epoch].get((world,channel), 0)):
            raise ValueError('reported use differs from observed window')
        if not self.credit.review(feedback):
            return False
        self._current[feedback.key] = feedback
        self._journal.append(['review',feedback.row()])
        return True

    def observe(self, epoch, visits):
        if type(epoch) is not int or epoch != len(self._visits):
            raise ValueError('wrong observation round')
        counts = Counter()
        for world, channel in visits:
            if channel not in self.channels:
                raise ValueError('unknown request channel')
            counts[_name(world),channel] += 1
        self._record([[w,c,n] for (w,c), n in sorted(counts.items())])

    def _record(self, counts):
        row = {}
        for world, channel, n in counts:
            if (channel not in self.channels or type(n) is not int or n <= 0
                    or (world,channel) in row):
                raise ValueError('invalid traffic')
            row[_name(world),channel] = n
        self._visits.append(row)
        self._journal.append(['observe',[[w,c,n] for (w,c), n in sorted(row.items())]])

    @property
    def completed(self):
        return len(self._visits)

    def lessons(self):
        """Decisions and latest reviews in acquisition order, including absences."""
        return tuple((trial, entry[2], entry[3], self._current.get(trial.key))
                     for entry in self._journal if entry[0] == 'buy'
                     for trial in (Trial(*entry[1]),))

    def estimate(self, demand, *, quality=True, split=True, memory='all'):
        """Return a scorer of transferable value, in units per future use."""
        dist = dict(demand)
        if (not dist or any(type(x) not in (int,float) or not 0 <= x <= 1
                            for x in dist.values()) or abs(sum(dist.values())-1) > 1e-8):
            raise ValueError('expected topic probabilities')
        if memory not in ('all','decay','window','shared','separate'):
            raise ValueError('unknown source memory')
        # Revisions keep the original teaching time. A rating of an unused
        # lesson consumes no evidence and does not displace another round.
        rounds = [[] for _ in self._visits]
        seen = {}
        for key, mark in self._current.items():
            teacher, (epoch, _, _) = self._owners[key]
            if mark.right or mark.wrong:
                seen.setdefault(teacher, set()).add(epoch)
                rounds[epoch].append((teacher, bool(mark.wrong)))
        if memory in ('shared','separate'):
            risks = _period_risks(rounds, sorted(seen), shared=memory=='shared')
        else:
            cutoff = {t:sorted(steps)[-3] for t, steps in seen.items() if len(steps) >= 3}
            good, bad = Counter(), Counter()
            for epoch, marks in enumerate(rounds):
                age = len(rounds) - epoch - 1
                mass = 2.**(-age/3) if memory == 'decay' else 1
                for teacher, failed in marks:
                    if memory == 'window' and epoch < cutoff.get(teacher, 0):
                        continue
                    votes = bad if failed else good
                    votes[teacher] += mass
            risks = {t:(.5+bad[t])/(5+good[t]+bad[t]) for t in seen}
        by_pair, by_world = Counter(), Counter()
        for age, visits in enumerate(reversed(self._visits)):
            for (w,c), count in visits.items():
                weight = count * 2.**(-age)
                by_pair[w,c] += weight
                by_world[w] += weight

        def score(item):
            w, s, c = item.need.world, item.source, item.channel
            if w not in dist or c not in self.channels:
                raise ValueError('incompatible estimate')
            k = len(self.channels)
            share = (1+by_pair[w,c])/(k+by_world[w]) if split else 1/k
            # Weak optimistic prior. Repeated applications of one taught
            # mapping are correlated and contribute only one judgement.
            risk = risks.get(s, .1) if quality else 0.
            return dist[w]*share*(1-5*risk)
        return score

    def pack(self):
        return json.dumps(dict(schema='vw-ev-1', scope=self.scope, channels=self.channels,
                               events=self._journal), sort_keys=True, separators=(',', ':')).encode()

    @classmethod
    def unpack(cls, raw, expected):
        if type(raw) is not bytes or sha256(raw).hexdigest() != expected:
            raise ValueError('changed returns')
        doc = parse_json(raw)
        if (type(doc) is not dict or doc.get('schema') != 'vw-ev-1' or type(doc.get('events')) is not list
                or type(doc.get('channels')) is not list):
            raise ValueError('invalid returns')
        result = cls(doc.get('scope'),tuple(doc['channels']))
        for entry in doc['events']:
            if type(entry) is not list or len(entry)<2 or type(entry[1]) is not list:
                raise ValueError('invalid event')
            kind, row, *rest = entry
            if kind == 'buy' and len(row) == 6 and len(rest) == 2:
                result.register(Trial(*row), *rest)
            elif kind == 'review' and len(row) == 5 and not rest:
                result.review(Review(*row))
            elif kind == 'observe' and not rest and all(type(r) is list and len(r)==3 for r in row):
                result._record(row)
            else:
                raise ValueError('invalid event')
        if raw != result.pack():
            raise ValueError('different replay')
        return result
