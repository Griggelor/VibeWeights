"""Estimate early and late paid GS effects separately from pre-auction bids."""
from base64 import b64encode
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from random import Random
import sys
from zlib import compress

from vibeweights import choice11jl as jl
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import displacement11jf as prev
else:
    import displacement11jf as prev

hb, gy, lab = prev.hb, prev.gy, prev.lab
SPLITS = prev.SPLITS
ARMS = prev.ARMS | dict(test=('learned', 'flex', 'hold', 'price', 'pool', 'late'))


def start(g):
    if type(g) is not int or g not in (*range(88), *range(100, 104)):
        raise ValueError('unknown JL classroom')
    return [(14000+4*g+k, 75000+24*g+6*k) for k in range(4)]


class Course(prev.Course):
    def pair(self, first, pupils, g, i, cap, arm, model, coin, c):
        t = 2*i
        rooms = self.rooms(first, 'scarce', t)
        menus = [room.menu(s, 'flex', None)[0] for room, s in zip(rooms, pupils, strict=True)]
        rates = tuple(m.quote for m in menus)
        x = jl.ia.features(rates, cap)
        alt, changed = jl.jf.allocate(rates, cap, True)
        hold = jl.purchase(arm, x, changed, model, coin)
        c.update(cap=cap, held=int(hold), opportunity=int(changed), different=int(hold and changed))
        ledger = gy.Budget(rates, cap, alt if hold else gy.order(rates, cap))
        receipts, updated, reports = [], [], []
        for room, old, menu, ticket in zip(rooms, pupils, menus, ledger.grants, strict=True):
            charge, new, views = room.buy(menu, ledger, ticket, old, 'flex')
            feedback, raw = self.apply(room, views[0], c, charge[2], t)
            reports.append(feedback.report)
            updated.append(replace(new, history=new.history+(feedback,)))
            receipts.append([ticket.slot, charge, views[0], sum(feedback.report.counts), raw])
        early = jl.jf.observed(tuple(reports))
        c['visible'] += early
        paid = ledger.close()
        if paid != sum(r[1][2] for r in receipts) or paid > cap-int(hold):
            raise ArithmeticError('mismatched early charges')
        students, rest, _, late, tail = self.settle(first, tuple(updated), t+1, cap-paid, False, c)
        c['unspent'] += rest
        return students, [x, int(hold), receipts, tail], jl.jf.Outcome(g, i, cap, changed, hold, early, late)

    def classroom(self, g, split, model):
        roster = start(g)
        if split not in SPLITS or g < 100 and g not in SPLITS[split]:
            raise ValueError('wrong JL split')
        first = tuple(hb.start(self.copies, n, root=root) for n, root in roster)
        arms = ARMS[split]
        pupils = dict.fromkeys(arms, first)
        scores = {a: Counter(intro=24, uses=192) for a in arms}
        trace, rows = [], []
        for i in range(3):
            cap = lab.cap('scarce', 6000+g, 2*i)
            coin = bool(Random(f'jl-assign-{g}-{i}').randrange(2))
            batch, observed = [], {}
            for a in arms:
                pupils[a], receipt, observed[a] = self.pair(
                    first, pupils[a], g, i, cap, a, model, coin, scores[a])
                batch.append(receipt)
            if split == 'check':
                f, h = observed.values()
                if batch[0][0] != batch[1][0] or f.changed != h.changed or (
                        not f.changed and batch[0] != batch[1]):
                    raise ArithmeticError('inconsistent paired arms')
                rows.append((batch[0][0], f, h))
                pupils = dict.fromkeys(arms, pupils[arms[int(coin)]])
            elif split == 'train':
                rows.append((batch[0][0], observed['random']))
            trace.append([cap, int(coin), batch])
        if self.snapshot() != self.protected or any(c['paid']+c['unspent'] != c['cap']
                                                    for c in scores.values()):
            raise ArithmeticError('lesson budget or donor changed')
        return trace, scores, rows


def validation(model, rows):
    curves, ref = model
    report = {}
    for cap in (0, 2, 3):
        losses = {a: [Fraction()]*3 for a in ('learned', 'zero', 'pool', 'price')}
        n = 0
        for x, f, h in rows:
            if not f.changed or cap not in (0, f.cap):
                continue
            n += 1
            targets = h.early-f.early, h.late-f.late
            forecasts = dict(learned=jl.estimate(x, curves), zero=(0, 0), pool=ref[0], price=ref[f.cap])
            for key, (early, late) in forecasts.items():
                a, b = early-targets[0], late-targets[1]
                for i, error in enumerate((a, b, a+b)):
                    losses[key][i] += error**2
        report[str(cap)] = dict(n=n, sse={k: list(map(prev.ratio, v)) for k, v in losses.items()},
                                passed=bool(n and all(losses['learned'][2] < losses[k][2]
                                                      for k in ('zero', 'pool', 'price'))))
    return report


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
            model = jl.learn(rows, tuple(groups))
            train = [(s['random'], s['flex']) for s in scores]
        elif split == 'check':
            calibration = validation(model, rows)
        else:
            differences = {a: prev.compare([(s['learned'], s[a]) for s in scores]) for a in ARMS[split][1:]}
            differences['full'] = prev.compare(train+[(s['learned'], s['flex']) for s in scores])
    actions = hb.go.validate(hb.go.isolated(course.jobs), len(course.jobs))
    if actions != course.expected:
        raise ArithmeticError('different isolated predictions')
    return dict(schema='vw-reserve-jl-1', published=0, arms=ARMS, totals=totals, traces=traces,
                curves=[[m.mean, m.slopes] for m in model[0]],
                reference={str(k): list(map(prev.ratio, v)) for k, v in model[1].items()},
                differences=differences, calibration=calibration, heads=len(actions),
                isolated=pin(encode(actions)), passed=calibration['0']['passed'] and
                all(d['passed'] for d in differences.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(encode(run()).decode())
