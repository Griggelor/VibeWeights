"""A single paid question or abstention. Later factual labels close each case."""
from collections import Counter
from dataclasses import astuple
from random import Random
import sys
import json
from pathlib import Path

from vibeweights.advice11gf import ARMS, Card, Model, check
from vibeweights.assess11fa import encode, pin
if __package__:
    from . import sources11fs as fs
else:
    import sources11fs as fs

TRAIN = range(1000, 1032)
TEST = range(1032, 1064)
FIELDS = ('right', 'wrong', 'open', 'paid', 'third', 'own', 'missing', 'delayed',
          'gained', 'dropped')


GF_PIN = '61478c23a1708bbdc1332fe5d44f3d2e0caf494a98ab890425f71348454e6584'


def calibration():
    path = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/social11gf/advice11gf.json'
    raw = path.read_bytes()
    if pin(raw) != GF_PIN:
        raise ValueError('unconfirmed GF training')
    return [(Card(tuple(card[0]), *card[1:]), action, reply, right, uses)
            for card, action, reply, right, uses in json.loads(raw)['training']]


def scene(key, correct, frequent, swap=False, workspace=None):
    """The host draws unobserved errors. The policy sees only the returned Card."""
    rng = Random('gf-open-'+key)
    risk = rng.randrange(3) == 0
    shared = rng.random() < (.21 if risk else .02)
    related = rng.random() < .18
    votes = []
    for j in range(2):
        missing = rng.random() < .10
        wrong = rng.random() < (.06 if j == int(swap) else .31)
        votes.append(None if missing else correct != (shared or wrong))
    if related and None not in votes:
        votes[1] = votes[0]
    if workspace is not None:
        admitted = fs.observe(*workspace, ('first', 'second'), votes, related)
    else:
        admitted = (votes[0], None if related and votes[0] is not None else votes[1])
    rank = tuple(0 if v is None else 1 if v else -1 for v in admitted)
    mode = rng.randrange(4)
    card = Card(rank, risk, frequent, rng.choice((1, 2, 4)), (1, 1, 4, 0)[mode], mode == 1)

    def pay(action):
        if not card.price(action):
            raise ValueError('no free inspection')
        source = Random(f'gf-pay-{key}-{action}')
        if source.random() < (.14 if action == 1 else .08):
            return 0
        error = (.34 if swap else .055) if action == 1 else (.025 if swap else .06)
        wrong = source.random() < error
        if action == 1 and shared and source.random() < .65:
            wrong = True
        return 1 if correct != wrong else -1
    return card, pay, (int(related and None not in votes), int(shared))


def batch(seed):
    cards, suppliers, outcomes, observations = [], [], [], []
    for group in fs.fg.fa.TEACHING:
        parent, state, _ = fs.fg.fa.history(group, seed)
        before = parent.pack()
        for profile in fs.fg.PROFILES:
            demand = fs.fg.fa.exam(seed, profile)
            for c in fs.fg.notices(seed, profile, parent, state):
                truth = fs.fg.draw(seed, profile, parent, c)[0]
                uses = demand[fs.fg.fa.turn_of(c.cue)][c.key]
                card, supply, info = scene(f'{seed}-{len(cards)}', truth, c.uses >= 5,
                                           workspace=(parent, c))
                cards.append(card)
                suppliers.append(supply)
                outcomes.append((truth, uses))
                observations.append(info)
        if before != parent.pack():
            raise ArithmeticError('changed council')
    return tuple(cards), suppliers, outcomes, observations


def explore(cards, seed):
    rng = Random(f'gf-order-{seed}')
    left, plan = len(cards), []
    for c in cards:
        options = [a for a in range(3) if (a != 2 or c.own) and c.price(a) <= left]
        a = rng.choice(options)
        left -= c.price(a)
        plan.append(a)
    return tuple(plan)


def execute(cards, suppliers, plan, *, limit=None):
    limit = len(cards) if limit is None else limit
    if (type(limit) is not int or not 0 <= limit <= len(cards)
            or type(plan) is not tuple or len(suppliers) != len(cards)
            or sum(c.price(a) for c, a in zip(cards, plan, strict=True)) > limit):
        raise ValueError('over budget or invalid plan')
    answer = tuple(s(a) if a else 0 for s, a in zip(suppliers, plan))
    if any(type(r) is not int or r not in (-1, 0, 1) for r in answer):
        raise ValueError('invalid teacher response')
    return answer


def settled(cards, actions, replies, outcomes):
    return [(c, a, r, correct, n) for c, a, r, (correct, n) in
            zip(cards, actions, replies, outcomes, strict=True)]


def score(rows, model, arm, details=None, overrides=None):
    if overrides is not None and (len(overrides) != len(rows) or any(
            type(pair) is not tuple or len(pair) != 2 or any(type(x) is not bool for x in pair)
            for pair in overrides)):
        raise ValueError('invalid committed decisions')
    total = Counter()
    best = model.best() if arm == "best" else None
    for i, (c, a, r, valid, uses) in enumerate(rows):
        check(c, a, r, valid, uses)
        if overrides is not None:
            before, after = overrides[i]
        elif arm == 'best':
            before = after = c.votes[best] == 1
        else:
            before = model.release(c, 0, 0)
            after = model.release(c, a, r)
        wait = uses//2 if a == 2 and c.delay else 0
        count = wait*before + (uses-wait)*after
        row = dict(right=count*valid, wrong=count*(not valid), open=uses-count,
                   paid=c.price(a), third=int(a == 1), own=int(a == 2),
                   missing=int(bool(a) and not r), delayed=int(bool(a == 2 and c.delay)),
                   gained=int(valid and not before)*count, dropped=int(valid and before)*(uses-count))
        total.update(row)
        if details is not None:
            kind = 'absent' if 0 in c.votes else 'agree' if c.votes[0] == c.votes[1] else 'conflict'
            details.setdefault(f'{kind}-{int(c.risk)}', Counter()).update(row, cases=1)
    return [total[k] for k in FIELDS]


def net(row, price=4):
    return row[0]-price*row[1]-row[3]


def summary(series, arms=ARMS):
    totals = {a: list(map(sum, zip(*(s[a] for s in series), strict=True))) for a in arms}
    diffs = {}
    for a in arms[1:]:
        d = sorted(net(s[arms[0]])-net(s[a]) for s in series)
        diffs[a] = [sum(d), sum(d[:-2]), sum(x > 0 for x in d), sum(x < 0 for x in d)]
    return dict(totals=totals, net={k: [net(v, p) for p in (2, 4, 8)] for k, v in totals.items()},
                differences=diffs, passed=all(d > 0 and trim > 0 and w > l for d, trim, w, l in diffs.values()))


def starts(values, allowed):
    seq = tuple(values)
    if (not seq or any(type(s) is not int or s not in allowed for s in seq)
            or len(set(seq)) != len(seq)):
        raise ValueError('invalid starts')
    return seq


def run(training=TRAIN, exam=TEST):
    training, exam = starts(training, TRAIN), starts(exam, TEST)
    examples, records, series, views, traces = [], [], [], {}, []
    tight, shifts = [], []
    for seed in (*training, *exam):
        cards, providers, labels, diagnostics = batch(seed)
        records.append([seed, [[int(t), n, int(c.frequent)] for c, (t, n) in zip(cards, labels)],
                        sum(x for x, _ in diagnostics), sum(y for _, y in diagnostics)])
        if seed in training:
            plan = explore(cards, seed)
            replies = execute(cards, providers, plan)
            examples.extend(settled(cards, plan, replies, labels))
            continue
        if seed == exam[0]:
            learned = Model.fit(examples)
            blind = Model.fit(examples, blind=True)
        models = {a: blind if a == 'blind' else learned for a in ARMS}
        plans = {a: m.plan(cards, a) for a, m in models.items()}
        observed = {a: execute(cards, providers, plan) for a, plan in plans.items()}
        traces.append([plans, observed])
        series.append({a: score(settled(cards, plans[a], observed[a], labels), models[a], a,
                                views if a == 'learned' else None) for a in ARMS})
        # Exploratory replay after the first study. The ceiling rarely bound.
        bound = len(cards)//4
        cap = {a: m.plan(cards, a, limit=bound) for a, m in models.items()}
        narrow = {a: execute(cards, providers, plan, limit=bound) for a, plan in cap.items()}
        tight.append({a: score(settled(cards, cap[a], narrow[a], labels), models[a], a)
                      for a in ARMS})
        shifts.append([bound, sum(i != j for i, j in zip(plans['learned'], cap['learned']))])
    history = [[astuple(c), a, r, t, n] for c, a, r, t, n in examples]
    return dict(schema='vw-gf-1', published=0, cases=records, training=history,
                fields=FIELDS, series=series, details=views,
                trace=pin(encode(traces)), summary=summary(series),
                exploratory=dict(changes=shifts, series=tight, summary=summary(tight)))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: advice11gf.py')
    print(encode(run()).decode())
