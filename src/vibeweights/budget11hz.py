"""Paid, per-activity HU transfers. The host retains the lineage ledger."""
from dataclasses import dataclass
from struct import Struct

from .fused11gm import Head
from .lineage11hu import LINKS, Ledger, ORIGINS
from .fusion11gp2 import WIDTH as FIT_WIDTH
from .specialists11gh import vector

SOURCES = ORIGINS + ''.join(LINKS)
# Activity, sender, six-bit provenance, signed GP2 row.
PACKET = Struct('>BBB9q')
ACTIONS = ('-', 'X', 'Y', 'XY', 'YX', 'direct', 'flat', 'reject_XY', 'reject_YX', 'double')
WIDTH = (0, 1, 1, 2, 2, 4, 6, 2, 2, 2)
LEARN = ACTIONS[:7]


@dataclass(slots=True)
class Allowance:
    limit: int
    spent: int = 0

    def __post_init__(self):
        if (type(self.limit) is not int or type(self.spent) is not int
                or not 0 <= self.spent <= self.limit):
            raise ValueError('invalid allowance')

    def charge(self, n):
        if type(n) is not int or not 0 <= n <= self.limit-self.spent:
            raise ValueError('budget exceeded')
        self.spent += n


def price(action):
    return WIDTH[ACTIONS.index(action)]*PACKET.size


def fixed(demand, limit, action, previous=None):
    """Keep earlier purchases in descending demand, filling new slots if allowed."""
    Allowance(limit)
    order = sorted(range(len(demand)), key=lambda j: -demand[j])
    result = ['-']*len(order)
    for j in order:
        move = previous[j] if previous is not None else action
        if price(move) <= limit:
            result[j] = move
            limit -= price(move)
    return tuple(result)


def credit(words, own, lessons, head):
    """Evaluate the chosen action against an observed local counterfactual only."""
    delta = dict.fromkeys((w for w, _ in own.weights), 0)
    if (type(words) is not tuple or sorted(words) != list(delta)
            or type(lessons) is not tuple or len(lessons) != len(words)*2
            or len({(w, x) for w, x, _ in lessons}) != len(lessons)
            or any(sum(v == w for v, _, _ in lessons) != 2 for w in words)
            or any(type(y) is not int or y not in (-1, 1) for _, _, y in lessons)):
        raise ValueError('invalid feedback')
    for w, x, label in lessons:
        correct = label < 0
        delta[w] += ((head.score(w, x) < 0) == correct) - ((own.score(w, x) < 0) == correct)
    return tuple(delta[w] for w in words)


def choose(demand, counts, limit, stats, previous=None, allowed=LEARN):
    """Multiple-choice knapsack over complete groups. Never inspect a donor here."""
    Allowance(limit)
    if (not demand or any(type(x) is not int or x < 0 for x in (*demand, *counts))
            or '-' not in allowed or any(a not in LEARN for a in allowed)):
        raise ValueError('invalid decision context')
    if previous is not None:
        plan, gains = previous
        if (len(plan) != len(demand) or len(gains) != len(demand)
                or any(a not in LEARN for a in plan)
                or any(type(v) is not int or abs(v) > 2 or (a == '-' and v)
                       for a, v in zip(plan, gains, strict=True))):
            raise ValueError('invalid earlier purchase')
    states = {0: (0, ())}
    for j, (need, count) in enumerate(zip(demand, counts, strict=True)):
        next_states = {}
        for action in allowed:
            total, n = stats.get((count > 8, action), (0, 0))
            if (type(n) is not int or n < 0 or type(total) is not int
                    or abs(total) > 2*n or (action == '-' and total)):
                raise ValueError('impossible paid gain')
            value = (1000*total)//(n+4)
            if previous and action != '-' and previous[0][j] == action:
                value += 250*previous[1][j]
            for used, (score, prefix) in states.items():
                cost = used + price(action)
                if cost <= limit:
                    candidate = (score + need*value, prefix+(action,))
                    if cost not in next_states or candidate > next_states[cost]:
                        next_states[cost] = candidate
        states = next_states
    # Prefer the cheaper plan in case of equal predicted utility.
    return max((score, -spent, plan) for spent, (score, plan) in states.items())[2]


@dataclass(frozen=True, slots=True)
class Delivery:
    head: Head
    packets: tuple
    routes: tuple


def forward(ledger, words, plan, fit, limit):
    """Transmit before receiver votes. Previously refused rows still cost bytes."""
    if (type(ledger) is not Ledger or type(plan) is not tuple or type(words) is not tuple
            or sorted(words) != [w for w, _ in ledger.receiver.local.weights]
            or len(plan) != len(words) or any(a not in ACTIONS for a in plan)):
        raise ValueError('incompatible purchase')
    vector(fit, FIT_WIDTH)
    if len(words) > 256 or any(len(row) != 9 for _, row in ledger.receiver.local.weights):
        raise ValueError('unsupported packet layout')
    account = Allowance(limit)
    if sum(map(price, plan)) > limit:
        raise ValueError('unfunded plan')
    receiver = ledger.receiver
    roots = {r.source: dict(r.weights) for r in ledger.roots}
    relays = {p.local.source: p for p in ledger.relays}
    packets, routes, model = [], [], {}
    for j, (word, move) in enumerate(zip(words, plan, strict=True)):
        used, rows = 0, []
        group = {'flat': SOURCES, 'direct': ORIGINS, 'double': 'XY', '-': ''}.get(
            move, move.split('_')[-1])
        for name in group:
            if name in roots:
                row, keys = roots[name][word], ()
            elif name in relays:
                pupil = relays[name]
                keys = tuple(s for s in LINKS[name] if move != 'flat' and s in roots
                             and pupil.supports(word, roots[s][word]))
                shared = tuple(s for s in keys if used & (1 << SOURCES.index(s)))
                if shared and move.startswith('reject'):
                    continue
                if move != 'double':
                    keys = tuple(s for s in keys if s not in shared)
                row = pupil.combine(word, tuple(roots[s][word] for s in keys), fit)
            else:
                continue
            mask = sum(1 << SOURCES.index(s) for s in (name, *keys))
            packet = PACKET.pack(j, SOURCES.index(name), mask, *row)
            account.charge(len(packet))
            packets.append(packet)
            record = PACKET.unpack(packet)
            if record != (j, SOURCES.index(name), mask, *row):
                raise ValueError('packet differs from committed offer')
            index, sender, parts, *values = record
            if move != 'double' and used & parts:
                raise ArithmeticError('duplicate ownership')
            if receiver.supports(words[index], tuple(values)):
                rows.append(tuple(values))
                routes.append((index, sender, parts))
                used |= parts
        model[word] = receiver.combine(word, tuple(rows), fit)
    return Delivery(Head.build(model), tuple(packets), tuple(routes))
