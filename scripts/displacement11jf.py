"""One randomized GS path for learning. Matched counterfactuals only for evaluation."""
from base64 import b64encode
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from random import Random
import sys
from zlib import compress

from vibeweights import budget11jf as jf
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import displace11ia as lab
else:
    import displace11ia as lab

hb, gy = lab.hb, lab.gy
SPLITS = dict(train=range(48), check=range(48, 64), test=range(64, 88))
ARMS = dict(train=('random', 'flex'), check=('flex', 'hold'),
            test=('price', 'flex', 'hold', 'pool', 'late'))


def start(g):
    if type(g) is not int or g not in (*range(88), *range(100, 104)):
        raise ValueError('unknown JF classroom')
    return [(12000+4*g+k, 68000+24*g+6*k) for k in range(4)]


def choice(arm, cap, model, coin):
    if arm in ('flex', 'hold', 'random'):
        return {'flex': False, 'hold': True, 'random': coin}[arm]
    if arm == 'price':
        return sum(model[cap]) > 0
    if arm == 'pool':
        return sum(model[0]) > 0
    if arm == 'late':
        return model[cap][1] > 0
    raise ValueError('unknown policy')


class Course(lab.Course):
    def settle(self, first, pupils, t, opening, hold, score):
        # A fresh set of classrooms per arm. Every buy goes through the GS ledger.
        rooms = self.rooms(first, 'scarce', t)
        menus = [room.menu(s, 'flex', None)[0] for room, s in zip(rooms, pupils, strict=True)]
        rates = tuple(m.quote for m in menus)
        if t % 2:
            slots, changed = gy.order(rates, opening), False
        else:
            slots, changed = jf.allocate(rates, opening, hold)
            score.update(held=int(hold), different=int(hold and changed), opportunity=int(changed))
        ledger = gy.Budget(rates, opening, slots)
        receipts, updated, reports = [], [], []
        for room, old, menu, ticket in zip(rooms, pupils, menus, ledger.grants, strict=True):
            charge, new, views = room.buy(menu, ledger, ticket, old, 'flex')
            feedback, raw = self.apply(room, views[0], score, charge[2], t)
            reports.append(feedback.report)
            updated.append(replace(new, history=new.history+(feedback,)))
            receipts.append([ticket.slot, charge, views[0], sum(feedback.report.counts), raw])
        observed = jf.observed(tuple(reports))
        score['visible'] += observed
        paid = ledger.close()
        if paid != sum(r[1][2] for r in receipts) or paid > opening:
            raise ArithmeticError('mismatched FT charges')
        return tuple(updated), opening-paid, changed, observed, receipts

    def classroom(self, g, split, model):
        first = tuple(hb.start(self.copies, n, root=root) for n, root in start(g))
        arms = ARMS[split]
        pupils = dict.fromkeys(arms, first)
        scores = {a: Counter(intro=24, uses=192) for a in arms}
        trace, rows = [], []
        for pair in range(3):
            cap = lab.cap('scarce', 4000+g, 2*pair)
            coin = bool(Random(f'jf-assign-{g}-{pair}').randrange(2))
            chosen = {a: choice(a, cap, model, coin) for a in arms}
            if split == 'check' and pupils['flex'] != pupils['hold']:
                raise ArithmeticError('different matched entry')
            batch, observed = [], {}
            for a in arms:
                c = scores[a]
                c['cap'] += cap
                middle, left, changed, early, r1 = self.settle(first, pupils[a], 2*pair, cap, chosen[a], c)
                pupils[a], rest, _, late, r2 = self.settle(first, middle, 2*pair+1, left, False, c)
                c['unspent'] += rest
                observed[a] = jf.Outcome(g, pair, cap, changed, chosen[a], early, late)
                batch.append([r1, r2])
            if split == 'check':
                f, h = observed.values()
                if f.changed != h.changed or not f.changed and batch[0] != batch[1]:
                    raise ArithmeticError('effect without displacement')
                rows.append((f, h))
                pupils = dict.fromkeys(arms, pupils[arms[int(coin)]])
            elif split == 'train':
                rows.append(observed['random'])
            trace.append([cap, int(coin), batch])
        if self.snapshot() != self.protected or any(c['paid']+c['unspent'] != c['cap']
                                                    for c in scores.values()):
            raise ArithmeticError('lesson budget or donor changed')
        return trace, scores, rows


def ratio(x):
    return [x.numerator, x.denominator]


def validation(model, rows):
    result = {}
    for cap in (0, 2, 3):
        data = [(f.cap, h.early+h.late-f.early-f.late) for f, h in rows
                if f.changed and cap in (0, f.cap)]
        sse = {key: sum((sum(model[c if key == 'price' else 0]) - d)**2
                        if key != 'zero' else d*d for c, d in data)
               for key in ('price', 'zero', 'pool')}
        result[str(cap)] = dict(n=len(data), sse={k: ratio(v) for k, v in sse.items()},
                                passed=bool(data) and sse['price'] < min(sse['pool'], sse['zero']))
    return result


def compare(pairs):
    diff = sorted(x['right']-y['right'] for x, y in pairs)
    rare = sum(x['rare']-y['rare'] for x, y in pairs)
    cost = sum(x['paid']-y['paid'] for x, y in pairs)
    win, loss = sum(d > 0 for d in diff), sum(d < 0 for d in diff)
    return dict(net=sum(diff), rare=rare, paid=cost, wins=win, losses=loss, trimmed=sum(diff[:-2]),
                passed=win > loss and sum(diff[:-2]) > 0 and rare >= 0 and cost <= 0)


def run():
    course = Course()
    model, traces, totals = None, {}, {}
    for split, groups in SPLITS.items():
        data = [course.classroom(g, split, model) for g in groups]
        traces[split] = b64encode(compress(encode([t for t, _, _ in data]), 9)).decode()
        scores = [s for _, s, _ in data]
        totals[split] = {}
        for a in ARMS[split]:
            count = Counter()
            for s in scores:
                count.update(s[a])
            totals[split][a] = count
        rows = tuple(r for _, _, group in data for r in group)
        if split == 'train':
            model = jf.prices(rows, tuple(groups))
            train = [(s['random'], s['flex']) for s in scores]
            samples = [[cap, int(held), len(part), sum(r.early for r in part), sum(r.late for r in part)]
                       for cap in (2, 3) for held in (False, True)
                       for part in [[r for r in rows if r.changed and r.cap == cap and r.held == held]]]
        elif split == 'check':
            calibration = validation(model, rows)
        else:
            differences = {a: compare([(s['price'], s[a]) for s in scores]) for a in ARMS[split][1:]}
            differences['full'] = compare(train+[(s['price'], s['flex']) for s in scores])
    actions = hb.go.validate(hb.go.isolated(course.jobs), len(course.jobs))
    if actions != course.expected:
        raise ArithmeticError('different isolated predictions')
    return dict(schema='vw-displacement-jf-1', published=0, arms=ARMS, totals=totals, traces=traces,
                samples=samples, model={str(k): [ratio(x), ratio(y)] for k, (x, y) in model.items()},
                differences=differences, calibration=calibration, heads=len(actions),
                isolated=pin(encode(actions)), passed=calibration['0']['passed'] and
                all(d['passed'] for d in differences.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
