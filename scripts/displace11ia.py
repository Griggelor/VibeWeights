"""Paid, paired FT trials and frozen decisions on three independent cohorts."""
from base64 import b64encode
from collections import Counter
from dataclasses import replace
from random import Random
import sys
from zlib import compress

from vibeweights import displace11ia as ia
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import lesson11hv as hv
else:
    import lesson11hv as hv

hb, gy = hv.lab, ia.gy
SPLITS = {'train': (0, 60), 'check': (60, 16), 'exam': (76, 16),
          'scarce': (92, 16), 'switch': (108, 16)}
TEST = ('id', 'ih')
BASE = ('flex', 'reserve', 'half')
ARMS = TEST + BASE + ('id_own', 'ih_own')
VIEWS = tuple(a+'_'+v for a in TEST for v in ('mean', 'withdrawn'))
# Separate HB classroom identities. All private catalogs use unadjusted GS.
LABEL = dict(zip(ARMS, ('joint', 'equal', 'flex', 'short', 'blind', 'own', 'matched'), strict=True))
ZERO = {m: ((0,)*12,)*2 for m in hb.hb.MEMORIES}


def cohort(split, i, development):
    offset, count = SPLITS[split]
    if type(i) is not int or not 0 <= i < (1 if development else count):
        raise ValueError('unknown group')
    if development:
        k = list(SPLITS).index(split)
        return 47000+24*k, 250+k, 250+k
    k = offset+i
    return 43504+24*k, 620+k, 612+k


def cap(split, budget, t):
    high = hb.limit(budget, t) == 8
    return {'scarce': (2, 3), 'switch': (2, 6)}.get(split, (4, 8))[high]


def assignment(arm, menus, opening, t, model, matched):
    rates = tuple(m.quote for m in menus)
    if arm == 'id':
        return ia.choose(rates, opening, t, model), False
    if arm == 'ih':
        return ia.protect(menus, opening, t, model)
    if arm.endswith('_own'):
        return hb.allocate('matched', rates, (opening,), matched), False
    if not t % 2:
        if arm == 'reserve':
            opening -= 1
        if arm == 'half':
            opening //= 2
    return gy.order(rates, opening), False


class Course:
    def __init__(self):
        self.copies, self.head, self.policy = hb.gg.hosts(), hb.lab.gg2(), hb.prior.load()
        self.protected = self.snapshot()
        self.jobs, self.expected = [], []

    def snapshot(self):
        return [hb.gg.fz.protected(h) for h in self.copies]

    def rooms(self, first, split, t):
        world = 'transfer' if split in ('scarce', 'switch') else 'exam'
        return [hb.Room(self.copies, s.series, t, self.head, self.policy, root=s.root,
                        situation=hv.situation(s.series, t, world)) for s in first]

    def apply(self, room, values, counter, price, t):
        job, actions, feedback, (_, right) = room.use(values)
        self.jobs.append(job)
        self.expected.append(actions)
        hits = [room.readings[j, a][0] for j, a in enumerate(actions)]
        rare = sum(h for w, h in zip(room.order, hits, strict=True) if room.order.count(w) == 1)
        counter.update(right=right, rare=rare, paid=price)
        counter['late' if t % 2 else 'early'] += price
        return feedback, (hb.bits(actions), ''.join(map(str, hits)))

    def group(self, split, index, development, model):
        root, source, budget = cohort(split, index, development)
        first = tuple(hb.start(self.copies, 4*source+k, root=root+6*k) for k in range(4))
        paired = split in ('train', 'check')
        arms = BASE[:2] if paired else ARMS
        pupils = dict.fromkeys(arms, first)
        trace, samples, windows = [], [], []
        for t in range(6):
            if not t % 2:
                opening = cap(split, budget, t)
                balances = dict.fromkeys(arms, opening)
                counters = {a: Counter() for a in (arms if paired else arms+VIEWS)}
                if paired:
                    successor = arms[Random(f'ia-next-{root}-{t}').randrange(2)]
            rooms = self.rooms(first, split, t)
            period, paid = [], {}
            for arm in arms:
                if paired and arm == 'reserve':
                    # Separate paid simulator state, including all FT caches.
                    rooms = self.rooms(first, split, t)
                students = pupils[arm]
                label = LABEL[arm]
                menus = tuple(r.menu(s, label, ZERO)[0] for r, s in zip(rooms, students, strict=True))
                rates = tuple(m.quote for m in menus)
                if any(q != hb.prior.rate(q.owner, m.options) for q, m in zip(rates, menus, strict=True)):
                    raise ArithmeticError('changed GS bid')
                if paired and not t % 2:
                    if arm == 'flex':
                        frozen = rates
                        x = ia.features(frozen, opening)
                    elif frozen != rates:
                        raise ArithmeticError('mismatched branches')
                matched = paid.get(arm[:2])
                slots, veto = assignment(arm, menus, balances[arm], t, model, matched)
                ledger = gy.Budget(rates, balances[arm], slots)
                counter = counters[arm]
                if not t % 2 and arm in TEST:
                    counter.update(veto=int(veto), changed=int(slots != gy.order(rates, opening)))
                updated, receipts, prices = [], [], []
                for room, old, menu, ticket in zip(rooms, students, menus, ledger.grants, strict=True):
                    charge, s, views = room.buy(menu, ledger, ticket, old, label)
                    kind, topic, price, imported = charge
                    prices.append(price)
                    feedback, raw = self.apply(room, views[0], counter, price, t)
                    updated.append(replace(s, history=s.history+(feedback,)))
                    visible = sum(feedback.report.counts)
                    counter['feedback_late' if t % 2 else 'feedback_early'] += visible
                    counter.update(imports=int(imported >= 0),
                                   rare_buys=int(kind > 0 and room.demand[topic] == 1))
                    bids = [(4*hb.KINDS.index(p.kind)+p.index, p.value) for p in menu.options]
                    row = [bids, ticket.slot, int(imported >= 0), visible, raw]
                    if arm in TEST:
                        for suffix, values in zip(('_mean', '_withdrawn'), views[1:], strict=True):
                            row.append(self.apply(room, values, counters[arm+suffix], price, t)[1])
                    receipts.append(row)
                spent = ledger.close()
                if spent != sum(prices) or (arm.endswith('_own') and prices != matched):
                    raise ArithmeticError('payment mismatch')
                balances[arm] -= spent
                paid[arm] = prices
                if balances[arm] < 0:
                    raise ArithmeticError('negative balance')
                pupils[arm] = tuple(updated)
                period.append(receipts)
            trace.append(period)
            if t % 2:
                windows.append((opening, counters))
                if paired:
                    samples.append((x, *(c['feedback_early']+c['feedback_late'] for c in counters.values())))
                    pupils = {a: tuple(replace(s, arm=LABEL[a]) for s in pupils[successor]) for a in arms}
        if self.snapshot() != self.protected:
            raise ArithmeticError('originals changed')
        return trace, windows, samples


def totals(windows):
    result = {a: Counter() for a in windows[0][1]}
    for _, counters in windows:
        for a, c in counters.items():
            result[a].update(c)
    return result


def compare(groups, a, b):
    d = sorted(g[a]['right']-g[b]['right'] for g in groups)
    return dict(net=sum(d), wins=sum(v > 0 for v in d), losses=sum(v < 0 for v in d),
                trimmed=sum(d[:-2]), rare=sum(g[a]['rare']-g[b]['rare'] for g in groups))


def summary(groups):
    scores = [totals(group) for group in groups]
    windows = sum(groups, [])
    overall = totals(windows)
    by_cap = {str(c): totals([w for w in windows if w[0] == c]) for c in sorted({w[0] for w in windows})}
    differences, passed = {}, {}
    for a in TEST:
        others = BASE+(a+'_own', a+'_mean')
        differences[a] = {b: compare(scores, a, b) for b in others}
        passed[a] = (all(d['net'] > 0 and d['wins'] > d['losses'] and d['rare'] >= 0
                         for d in differences[a].values()) and differences[a]['flex']['trimmed'] > 0
                     and overall[a]['paid'] <= overall['flex']['paid'])
    rare = compare(scores, 'ih', 'id')
    passed['ih'] &= rare['rare'] > 0 and rare['net'] >= 0
    return dict(totals=overall, by_cap=by_cap, differences=differences, protection=rare, passed=passed)


def calibration(train, check, model):
    mean = ia.rounded(sum(b-a for _, a, b in train)*ia.UNIT, len(train))
    errors = Counter()
    for x, a, b in check:
        for name, value in (('zero', 0), ('average', mean), ('learned', ia.predict(x, model))):
            errors[name] += ((b-a)*ia.UNIT-value)**2
    return dict(pairs=len(check), mean=mean, sse=errors, passed=errors['learned'] < min(errors['zero'], errors['average']))


def run(*, development=False):
    if type(development) is not bool:
        raise ValueError('invalid development flag')
    course, model = Course(), None
    traces, results, passed = {}, {}, {}
    for split, (_, size) in SPLITS.items():
        data = [course.group(split, i, development, model) for i in range(1 if development else size)]
        traces[split] = b64encode(compress(encode([trace for trace, _, _ in data]), 9)).decode()
        groups = [windows for _, windows, _ in data]
        if split in ('train', 'check'):
            samples = tuple(row for _, _, rows in data for row in rows)
            results[split] = totals(sum(groups, []))
            if split == 'train':
                train = samples
                model = ia.learn(train)
            else:
                results['calibration'] = calibration(train, samples, model)
                passed['ia'] = results['calibration']['passed']
                course.copies = hb.gg.hosts()
        else:
            results[split] = summary(groups)
    passed.update(results['exam']['passed'])
    passed['il'] = all(all(results[s]['passed'].values()) for s in ('scarce', 'switch'))
    actions = hb.go.validate(hb.go.isolated(course.jobs), len(course.jobs))
    if actions != course.expected:
        raise ArithmeticError('different isolated predictions')
    return dict(schema='vw-displace-1', published=0, development=development, model=model, arms=ARMS,
                results=results, traces=traces, heads=len(actions), isolated=pin(encode(actions)), passed=passed)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
