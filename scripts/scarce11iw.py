"""PT11IW. Scarce FT group auctions and restartable paired online learning."""
from base64 import b64decode, b64encode
from collections import Counter
from dataclasses import asdict, dataclass, replace
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from zlib import compress, decompress

from vibeweights import scarce11iw as iw
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import displace11ia as lab, recover11ib as ib
else:
    import displace11ia as lab
    import recover11ib as ib

ia, hb, gy = iw.ia, lab.hb, lab.gy
require, journal = ib.require, ib.journal
SPLITS = dict(train=range(64), check=range(64, 88), scarce=range(88, 104), switch=range(104, 120))
DEBUG = dict(train=(200, 201), check=(202, 203), scarce=(204,), switch=(205,))
PAIRED = ('flex', 'reserve')


def roster(g):
    if type(g) is not int or g not in range(136) and g not in range(200, 240):
        raise ValueError('unknown IW group')
    return tuple((4*(2008+g)+k, 62000+24*g+6*k) for k in range(4))


def cap(g, t):
    switch = 32 <= g < 64 or 76 <= g < 88 or 104 <= g < 120 or g in (201, 203, 205)
    return lab.cap('switch' if switch else 'scarce', 2100+g, t)


def pack(data):
    return b64encode(compress(encode(data), 9)).decode()


class Course(lab.Course):
    """Same frozen IA controls. The scarce distribution also enters training."""
    def settle(self, arm, rooms, students, t, opening, counters, model, matched):
        label = lab.LABEL[arm]
        menus = tuple(r.menu(s, label, lab.ZERO)[0] for r, s in zip(rooms, students, strict=True))
        rates = tuple(m.quote for m in menus)
        require(all(m.quote == hb.prior.rate(m.quote.owner, m.options) for m in menus))
        slots, veto = lab.assignment(arm, menus, opening, t, model, matched)
        ledger = gy.Budget(rates, opening, slots)
        c = counters[arm]
        if not t % 2 and arm in lab.TEST:
            c.update(veto=int(veto), changed=int(slots != gy.order(rates, opening)))
        after, receipts, prices = [], [], []
        for room, old, menu, ticket in zip(rooms, students, menus, ledger.grants, strict=True):
            charge, s, views = room.buy(menu, ledger, ticket, old, label)
            kind, topic, price, imported = charge
            prices.append(price)
            feedback, raw = self.apply(room, views[0], c, price, t)
            after.append(replace(s, history=s.history+(feedback,)))
            visible = sum(feedback.report.counts)
            c['feedback_late' if t % 2 else 'feedback_early'] += visible
            c.update(imports=int(imported >= 0), rare_buys=int(kind > 0 and room.demand[topic] == 1))
            bids = [(4*hb.KINDS.index(p.kind)+p.index, p.value) for p in menu.options]
            row = [bids, ticket.slot, int(imported >= 0), visible, raw]
            if arm in lab.TEST:
                for suffix, values in zip(('_mean', '_withdrawn'), views[1:], strict=True):
                    row.append(self.apply(room, values, counters[arm+suffix], price, t)[1])
            receipts.append(row)
        spent = ledger.close()
        require(spent == sum(prices) <= opening and (not arm.endswith('_own') or prices == matched))
        return tuple(after), rates, receipts, prices

    def trial(self, g, model=None):
        first = tuple(hb.start(self.copies, n, root=root) for n, root in roster(g))
        paired = model is None
        arms = PAIRED if paired else lab.ARMS
        students = dict.fromkeys(arms, first)
        trace, windows, samples = [], [], []
        for t in range(6):
            if not t % 2:
                opening = cap(g, t)
                balances = dict.fromkeys(arms, opening)
                counters = {a: Counter() for a in (arms if paired else arms+lab.VIEWS)}
                if paired:
                    successor = Random(f'ia-next-{first[0].root}-{t}').choice(arms)
            period, paid = [], {}
            for arm in arms:
                if paired or arm == arms[0]:
                    rooms = self.rooms(first, 'scarce', t)
                students[arm], rates, receipts, paid[arm] = self.settle(
                    arm, rooms, students[arm], t, balances[arm], counters, model, paid.get(arm[:2]))
                if paired and not t % 2:
                    if arm == 'flex':
                        offered = rates
                        x = ia.features(rates, opening)
                    else:
                        require(offered == rates)
                balances[arm] -= sum(paid[arm])
                period.append(receipts)
            trace.append(period)
            if t % 2:
                windows.append((opening, counters))
                if paired:
                    samples.append((x, *(c['feedback_early']+c['feedback_late'] for c in counters.values())))
                    students = {a: tuple(replace(s, arm=lab.LABEL[a]) for s in students[successor])
                                for a in arms}
        require(self.snapshot() == self.protected)
        return trace, windows, samples


def calibrate(train, check, model, all_model):
    mean = ia.rounded(sum(b-a for _, a, b in train)*ia.UNIT, len(train))

    def measure(rows):
        errors = Counter()
        for x, a, b in rows:
            for name, value in (('zero', 0), ('average', mean), ('learned', ia.predict(x, model)),
                                ('all', ia.predict(x, all_model))):
                errors[name] += ((b-a)*ia.UNIT-value)**2
        return dict(n=len(rows), sse=errors)
    result = measure(check)
    errors = result['sse']
    result.update(mean=mean, by_cap={str(c): measure([r for r in check if r[0][1] == 25*(c-4)])
                                    for c in (2, 3, 6)},
                  passed=bool(check) and all(errors['learned'] < errors[k] for k in ('zero', 'average', 'all')))
    return result


def frozen(development=False):
    course, model = Course(), None
    traces, results = {}, {}
    for split, groups in (DEBUG if development else SPLITS).items():
        data = [course.trial(g, model if split in ('scarce', 'switch') else None) for g in groups]
        traces[split] = pack([trace for trace, _, _ in data])
        windows = [w for _, w, _ in data]
        if split in ('train', 'check'):
            all_rows = tuple(r for _, _, rows in data for r in rows)
            rows = iw.displaced(all_rows)
            results[split] = dict(totals=lab.totals(sum(windows, [])), pairs=len(all_rows), changed=len(rows),
                                  positive=sum(b > a for _, a, b in rows), negative=sum(b < a for _, a, b in rows))
            if split == 'train':
                train = rows
                model, all_model = ia.learn(train), ia.learn(all_rows)
            else:
                results['calibration'] = calibrate(train, rows, model, all_model)
        else:
            results[split] = lab.summary(windows)
    actions = hb.go.validate(hb.go.isolated(course.jobs), len(course.jobs))
    require(actions == course.expected)
    return dict(model=model, all_model=all_model, results=results, traces=traces,
                heads=len(actions), isolated=pin(encode(actions)))


@dataclass(frozen=True)
class State:
    arms: tuple
    t: int = 0
    samples: tuple = ()
    balances: tuple = ()
    early: tuple = ()
    choice: iw.Decision | None = None


class Online(ib.Course):
    """Reuse the checked IB settlement, including HW restoration of private FT data."""
    def __init__(self, g):
        if type(g) is not int or g not in range(120, 136) and g not in range(206, 240):
            raise ValueError('unknown IW restart')
        self.index = g
        self.group = 2100+g
        self.roster = roster(g)
        self.head, self.model = hb.lab.gg2(), hb.prior.load()
        self.copies = hb.gg.hosts()
        self.protected = [hb.gg.fz.protected(h) for h in self.copies]

    def contract(self):
        return encode(dict(json.loads(ib.hw.Course.contract(self)), schema='vw-online-iw-1',
                           arm='paired', caps=[cap(self.index, t) for t in (0, 2, 4)]))

    def step(self, state, *, record=None):
        t = state.t
        auction = iw.Auction(t, state.samples)
        openings = state.balances if t % 2 else (cap(self.index, t),)*2
        data, after, balances, visible = [], [], [], []
        for i, (students, opening) in enumerate(zip(state.arms, openings, strict=True)):
            args = (students, auction, opening, bool(i))
            path = (self.teach(*args, ib.NORMAL) if record is None
                    else self.replay(*args, record['arms'][i]))
            updated, left, rates, flex, receipts = path
            if not t % 2:
                if i == 0:
                    offered = rates
                else:
                    require(rates == offered)
            after.append(updated)
            balances.append(left)
            visible.append(iw.visible(tuple(s.history[-1].report for s in updated)))
            data.append(dict(opening=opening, left=left, flex=flex, receipts=receipts))
        choice = state.choice if t % 2 else auction.decision
        samples = state.samples
        if t % 2:
            scores = tuple(a+b for a, b in zip(state.early, visible, strict=True))
            samples += iw.displaced(((choice.x, *scores),))
            next_state = State((after[choice.branch],)*2, t+1, samples)
        else:
            next_state = State(tuple(after), t+1, samples, tuple(balances), tuple(visible), choice)
        row = dict(t=t, arms=data, choice=asdict(choice), model=ia.learn(samples) if samples else ())
        return next_state, encode(row)

    def restore(self, intro, rows):
        first, _ = ib.hw.Course.restore(self, intro, ())
        state = State((first,)*2)
        for body in rows:
            state, expected = self.step(state, record=json.loads(body))
            require(body == expected)
        return state

    def advance(self, path, t, checkpoint=None):
        def calculate(intro, rows):
            state = self.restore(intro, rows)
            updated, body = self.step(state)
            require(self.step(state, record=json.loads(body)) == (updated, body))
            return body
        return journal.advance(path, self.contract(), t, calculate, checkpoint=checkpoint)

    def uninterrupted(self):
        first = self.initial()
        state = State((first,)*2)
        rows, flex = [], []
        baseline = first
        for t in range(6):
            state, body = self.step(state)
            rows.append(body)
            opening = left if t % 2 else cap(self.index, t)
            baseline, left, batch = ib.hw.Course.teach(self, baseline, t, opening)
            flex.append(json.loads(batch))
        return self.intro(first), tuple(rows), state, flex


def worker(g, path, phase):
    course = Online(g)
    stop = g % 4+1
    def interrupt(point):
        if phase == point:
            os._exit(71 if point == 'before' else 72)
    if phase in ('before', 'after'):
        if phase == 'before':
            for t in range(stop):
                course.advance(path, t)
        course.advance(path, stop, checkpoint=interrupt)
        raise ArithmeticError('checkpoint missed')
    require(phase == 'finish')
    try:
        journal.advance(path, course.contract(), stop, lambda *_: sys.exit('double payment'))
    except journal.StalePeriod:
        pass
    else:
        raise ArithmeticError('stale period accepted')
    for t in range(stop+1, 6):
        course.advance(path, t)


def restart(path, g):
    course = Online(g)
    intro, rows, expected, flex = course.uninterrupted()
    contract = course.contract()
    journal.create(path, contract, course.intro(course.initial()))
    stop = g % 4+1
    exits = []
    for phase, code, count in (('before', 71, stop), ('after', 72, stop+1), ('finish', 0, 6)):
        cmd = [sys.executable, '-B', '-W', 'error']
        if sys.flags.optimize:
            cmd.append('-O')
        cmd.extend([str(Path(__file__).resolve()), '--worker', str(g), str(path), phase])
        exits.append(subprocess.run(cmd, timeout=60).returncode)
        initial, recorded, tip = journal.read(path, contract)
        require(exits[-1] == code and (initial, recorded) == (intro, rows[:count]))
    require(course.restore(initial, recorded) == expected)
    return dict(g=g, stop=stop, exits=exits, tip=tip, rows=[json.loads(r) for r in recorded], flex=flex)


def online_results(groups):
    counts = {k: Counter() for k in ('main', 'probe', 'flex')}
    transitions = Counter()
    for group in groups:
        last = []
        for row, flex in zip(group['rows'], group['flex'], strict=True):
            c = row['choice']
            branch = int(c['predicted'] > 0)
            if not row['t'] % 2:
                transitions.update(displaced=int(bool(c['x'][4])), reserve=int(bool(c['x'][4]) and branch),
                                   vs_first=int(bool(c['x'][4]) and branch != int(c['frozen'] > 0)))
            if row['model'] != last:
                transitions.update(model=1)
            last = row['model']
            for name, batch in (('main', row['arms'][branch]), ('probe', row['arms'][1-branch]), ('flex', flex)):
                for r in batch['receipts']:
                    counts[name].update(paid=r['charge'][2], visible=sum(r['counts']), right=r['right'], decisions=1)
    return dict(counts=counts, transitions=transitions)


def run():
    doc = frozen()
    with TemporaryDirectory() as d:
        groups = [restart(Path(d)/f'{g}.db', g) for g in range(120, 124)]
    return dict(doc, schema='vw-scarce-iw-1', published=0, online=online_results(groups), resumes=pack(groups))



def archived():
    # Bind both earlier training streams. Neither check nor deployment rows enter.
    root = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
    for name, digest, count in (
            ('effort11hy/ia.json', 'c7c1140d05d88a61dd6e047fc2b77d7a3a1ebe9d0f5f39e9d129e3714b5e9a67', 60),
            ('source11is/iw.json', '9910b800f7227ac3412879663d3175bedb9c1a2123f8a63f5ac089d21bbb21d7', 64)):
        raw = (root/name).read_bytes()
        require(pin(raw) == digest)
        doc = json.loads(raw)
        traces = json.loads(decompress(b64decode(doc['traces']['train'], validate=True)))
        for g, trace in zip(range(count), traces, strict=True):
            for t in (0, 2, 4):
                opening = hb.limit(612+g, t) if count == 60 else cap(g, t)
                rates = tuple(gy.Rates(str(i), tuple((2-(tag//4)%2, v) for tag, v in row[0]))
                              for i, row in enumerate(trace[t][0]))
                scores = [sum(r[3] for period in trace[t:t+2] for r in period[a]) for a in range(2)]
                yield ia.features(rates, opening), *scores


def extra_group(g):
    course = Online(g)
    intro, rows, end, flex = course.uninterrupted()
    students = course.initial()
    require(course.intro(students) == intro)
    double = []
    for t in range(6):
        opening = left if t % 2 else 2*cap(g, t)
        students, left, batch = ib.hw.Course.teach(course, students, t, opening)
        double.append(json.loads(batch))
    return dict(g=g, rows=[json.loads(r) for r in rows], flex=flex, double=double), end.samples


def followup():
    broad = tuple(archived())
    train = iw.displaced(broad)
    model, all_model = ia.learn(train), ia.learn(broad)
    groups, rows = zip(*(extra_group(g) for g in range(124, 136)), strict=True)
    test = sum(rows, ())
    summary = online_results(groups)
    counts = summary['counts']
    counts['double'] = Counter()
    scores = []
    for group in groups:
        score = online_results([group])['counts']
        score['double'] = Counter()
        for batch in group['double']:
            for r in batch['receipts']:
                score['double'].update(paid=r['charge'][2], visible=sum(r['counts']), right=r['right'], decisions=1)
        counts['double'].update(score['double'])
        scores.append(score)
    diffs = {}
    for baseline in ('flex', 'double'):
        d = sorted(s['main']['right']-s[baseline]['right'] for s in scores)
        diffs[baseline] = dict(net=sum(d), wins=sum(v > 0 for v in d), losses=sum(v < 0 for v in d),
                              trimmed=sum(d[:-2]))
    paid = counts['main']['paid']+counts['probe']['paid']
    passed = (paid <= counts['double']['paid'] and
              all(d['net'] > 0 and d['trimmed'] > 0 and d['wins'] > d['losses'] for d in diffs.values()))
    return dict(schema='vw-scarce-iw-extra-1', published=0, groups=pack(groups), model=model, all_model=all_model,
                pairs=len(broad), changed=len(train), calibration=calibrate(train, test, model, all_model),
                online=summary, differences=diffs, paid=paid, passed=passed)


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == '--worker':
        worker(int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
    elif sys.argv[1:] == ['--followup']:
        print(encode(followup()).decode())
    elif len(sys.argv) == 1:
        print(encode(run()).decode())
    else:
        raise SystemExit('unexpected arguments')
