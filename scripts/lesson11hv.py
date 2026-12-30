"""FT purchases made from per-activity estimates under HB's shared budget."""
from base64 import b64encode
from collections import Counter
from dataclasses import replace
from random import Random
import sys
from zlib import compress

from vibeweights import lesson11hv as hv
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import classroom11hb as lab
else:
    import classroom11hb as lab

hb, gg, gy, gs = lab.hb, lab.gg, lab.gy, lab.gs
ARMS = ('joint', 'flex', 'nowait', 'short', 'equal', 'matched', 'local')
CONTROLS = ('flex', 'nowait', 'short', 'equal', 'matched', 'mean')
SPLITS = ('train', 'exam', 'transfer')
OFFSETS = (0, 64, 88)


def cohort(split, i, development):
    g = (4*SPLITS.index(split) if development else OFFSETS[SPLITS.index(split)]) + i
    return ((47000 if development else 40816) + 24*g,
            (250 if development else 108) + g, (250 if development else 100) + g)


def situation(n, t, split):
    # HB advances every two periods for these sequence IDs. The first
    # two series advance every three, with the original demand at time t.
    world, demand, receipt, validity = lab.scenario(n, t)
    if split != 'transfer':
        world, _, receipt, validity = lab.scenario(n, 2*(t//3))
    return world, demand, receipt, validity


class Room(lab.Room):
    def activities(self, student, arm, models=None):
        if arm not in ('joint', 'flex', 'nowait', 'short', 'equal'):
            raise ValueError('ineligible activity arm')
        self._check(student, arm)
        counts = tuple(sum(w == word for w, _, _ in student.lessons) for word in lab.WORDS)
        state = gs.State(lab.lab.values(list(self.head), student.lessons), counts, self.offers, self.demand)
        options = gs.quotes(state, self.model)[1:]
        values = tuple(p.value for p in options)
        if arm != 'flex' and self.t % 2 == 0:
            memory = 'short' if arm == 'short' else 'adaptive'
            _, rates = hb.forecast(student.history, memory)
            values = hv.corrected(state, options, rates, models[memory], nowait=arm == 'nowait')
        quote = gy.Rates(self.owner, tuple((p.cost, v) for p, v in zip(options, values, strict=True)))
        menu = hb.Menu(state, options, quote, self.revision(student, arm))
        with self._lock:
            if arm in self.closed:
                raise ValueError('classroom already settled')
            self.issued[self.owner, arm] = menu
        return menu


def train_one(copies, root, n, budget, head, policy):
    student = lab.start(copies, n, root=root)
    for t in range(6):
        room = Room(copies, n, t, head, policy, root=root, situation=situation(n, t, 'train'))
        menu = room.activities(student, 'flex')
        if not t % 2:
            price = lab.limit(budget, t)//4
            index = Random(f'hv-activity-{root}-{t}').randrange(4)
            bids = hv.freeze(menu.state, menu.options, index, price, student.history)
            draw = Random(f'hv-draw-{root}-{t}').randrange(2+len(bids))
            reward = spent = 0
        slot = -1
        if (t % 2 and draw == hv.LATER) or (not t % 2 and draw >= hv.OWN):
            plans = hv.pair(menu.options, index, price)
            slot = menu.options.index(plans[int(draw == hv.SOURCE)])
        ledger = gy.Budget((menu.quote,), price-spent, (slot,))
        charge, student, views = room.buy(menu, ledger, ledger.grants[0], student, 'flex', all_options=True)
        spent += ledger.close()
        if charge[2] and (charge[1] != index or charge[2] != price):
            raise ArithmeticError('different randomized lesson')
        _, _, feedback, _ = room.use(views[0])
        student = replace(student, history=student.history + (feedback,))
        report = feedback.report
        reward += sum(count-2*seen for w, count, seen in zip(room.order, report.counts, report.seen, strict=True)
                      if w == lab.WORDS[index])
        if t % 2:
            if spent != price*int(draw != hv.DECLINE):
                raise ArithmeticError('changed randomized price')
            yield hv.Trial(bids, draw, reward), (root, t, index, price, draw, reward)


def apply(room, values, jobs, expected):
    job, actions, feedback, (_, right) = room.use(values)
    jobs.append(job)
    expected.append(actions)
    rare = sum(room.readings[j, a][0] for j, a in enumerate(actions) if room.order.count(room.order[j]) == 1)
    return feedback, (right, rare)


def check_flexible(menus, policy, balance, choices):
    """Compare actual GS actions, including tie order, before paying either way."""
    full = [gs.quotes(m.state, policy)[1:] for m in menus]
    quotes = tuple(lab.prior.rate(m.quote.owner, options) for m, options in zip(menus, full, strict=True))
    alternative = gy.order(quotes, sum(balance))
    for menu, options, i, j in zip(menus, full, choices, alternative, strict=True):
        if (None if i < 0 else menu.options[i]) != (None if j < 0 else options[j]):
            raise ArithmeticError('different unrestricted GS decision')


def group_run(copies, split, group, head, policy, models, jobs, expected):
    start, source, budget = group
    first = tuple(lab.start(copies, 4*source+k, root=start+6*k) for k in range(4))
    pupils = dict.fromkeys(ARMS, first)
    balances, early = {}, {}
    totals = {a: Counter() for a in (*ARMS, 'mean', 'withdrawn')}
    trace = bytearray()
    for t in range(6):
        rooms = [Room(copies, s.series, t, head, policy, root=s.root, situation=situation(s.series, t, split))
                 for s in first]
        cap = lab.limit(budget, t)
        matched = None
        for arm in ARMS:
            students = pupils[arm]
            full = arm in ('joint', 'nowait', 'short', 'equal')
            menus = [room.activities(s, arm, models) if full else room.menu(s, arm, None)[0]
                     for room, s in zip(rooms, students, strict=True)]
            quotes = tuple(m.quote for m in menus)
            balance = balances[arm] if t % 2 else (cap//4,)*4
            choices = lab.allocate(arm, quotes, balance, matched)
            if arm == 'flex':
                check_flexible(menus, policy, balance, choices)
            ledger = gy.Budget(quotes, sum(balance), choices)
            updated, prices = [], []
            counter = totals[arm]
            for k, (room, student, menu, ticket) in enumerate(zip(rooms, students, menus, ledger.grants, strict=True)):
                charge, student, views = room.buy(menu, ledger, ticket, student, arm, all_options=full)
                kind, index, price, imported = charge
                prices.append(price)
                feedback, result = apply(room, views[0], jobs, expected)
                updated.append(replace(student, history=student.history+(feedback,)))
                counter.update(right=result[0], rare=result[1], paid=price, early=price*(1-t%2),
                               late=price*(t%2), imports=int(imported >= 0), skipped=int(not price),
                               rejected=int(kind == 4 and imported < 0))
                if price:
                    counter[f'buy_{index}'] += 1
                if t % 2:
                    if not early[arm, k]:
                        counter['later_own' if kind in (1, 2) else 'later_source' if kind else 'neither'] += 1
                else:
                    early[arm, k] = price
                trace.extend((16*kind + 2*(index+1) + int(imported >= 0), *result))
                if arm == 'joint':
                    for other, values in zip(('mean', 'withdrawn'), views[1:], strict=True):
                        _, scores = apply(room, values, jobs, expected)
                        trace.extend(scores)
                        totals[other].update(right=scores[0], rare=scores[1], paid=price)
                elif arm == 'flex' and imported >= 0:
                    _, scores = apply(room, views[2], jobs, expected)
                    trace.append(scores[0])
                if arm in ('joint', 'flex') and imported >= 0:
                    delta = result[0]-scores[0]
                    counter['better' if delta > 0 else 'worse' if delta < 0 else 'same'] += 1
                    counter.update(gained=max(delta, 0), lost=max(-delta, 0))
            spent = ledger.close()
            if arm == 'joint':
                matched = prices
            if spent != sum(prices) or (arm == 'matched' and prices != matched):
                raise ArithmeticError('unmatched payment')
            balances[arm] = (tuple(b-c for b, c in zip(balance, prices, strict=True))
                             if arm == 'equal' else (sum(balance)-spent,))
            if min(balances[arm]) < 0:
                raise ArithmeticError('overspent')
            pupils[arm] = tuple(updated)
    return sum(lab.limit(budget, t) for t in (0, 2, 4)), totals, b64encode(trace).decode()


def summarize(groups):
    totals = {a: Counter() for a in (*ARMS, 'mean', 'withdrawn')}
    rows = []
    for cap, counters, trace in groups:
        for a in totals:
            if not 0 <= counters[a]['paid'] <= cap:
                raise ArithmeticError('group exceeded budget')
            totals[a].update(counters[a])
        rows.append([cap, trace, [[counters[a][k] for k in ('right', 'rare', 'paid')] for a in totals]])
    differences = {}
    for a in CONTROLS:
        d = sorted(x['joint']['right']-x[a]['right'] for _, x, _ in groups)
        differences[a] = dict(net=sum(d), wins=sum(v > 0 for v in d), losses=sum(v < 0 for v in d),
                              trimmed=sum(d[:-2]), rare=totals['joint']['rare']-totals[a]['rare'])
    passed = (all(v['net'] > 0 and v['wins'] > v['losses'] and v['rare'] >= 0 for v in differences.values())
              and differences['flex']['trimmed'] > 0)
    return dict(cap=sum(row[0] for row in rows), groups=rows, totals=totals, differences=differences, passed=passed)


def run(*, development=False):
    if type(development) is not bool:
        raise ValueError('invalid development flag')
    copies, head, policy = gg.hosts(), lab.lab.gg2(), lab.prior.load()
    protected = [gg.fz.protected(h) for h in copies]
    training = []
    for i in range(1 if development else 64):
        start, source, budget = cohort('train', i, development)
        for k in range(4):
            training.extend(train_one(copies, start+6*k, 4*source+k, budget, head, policy))
    models = hv.learn([trial for trial, _ in training])
    if protected != [gg.fz.protected(h) for h in copies]:
        raise ArithmeticError('changed original during training')
    copies = gg.hosts()
    jobs, expected, results = [], [], {}
    for split in SPLITS[1:]:
        data = [group_run(copies, split, cohort(split, i, development), head, policy, models, jobs, expected)
                for i in range(1 if development else 24)]
        results[split] = summarize(data)
    if protected != [gg.fz.protected(h) for h in copies]:
        raise ArithmeticError('changed original during exam')
    actions = lab.go.validate(lab.go.isolated(jobs), len(jobs))
    if actions != expected:
        raise ArithmeticError('divergent isolated predictions')
    return dict(schema='vw-lesson-1', published=0, development=development, gg2=lab.go.gk.HEAD_ID,
                gs=lab.prior.REFERENCE, activities=lab.WORDS, arms=(*ARMS, 'mean', 'withdrawn'),
                trials=[row for _, row in training], models=models,
                design=b64encode(compress(encode([trial.bids for trial, _ in training]), 9)).decode(), results=results, heads=len(jobs),
                isolated=pin(encode(actions)), passed=all(v['passed'] for v in results.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
