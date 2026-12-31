"""Rebuild KS development schools and run PT11KZ without sharing live predictions."""
import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
from random import Random

import numpy as np
from vibeweights import query11kz as kz
from vibeweights.portable11jo import predict
from vibeweights.transfer11jv import identity

if __package__:
    from . import holdout11ks as ks
else:
    import holdout11ks as ks

KR = ks.pools.INVENTORY.with_name('kr.json')
KS = '9bbc9d54d0923b28b3db46d15eadb7b48610d0cd092a27ddb9b014447430f737'
PRICES = (1, 4)
LAGS = (0, 2)
PRIMARY = ('all', 'half', 'none', 'rise', 'fall')
PROFILES = (*PRIMARY, 'recall', 'expiry')
RANDOM = tuple(f'random{i}' for i in range(16))
ADAPT = ('learned', 'frozen', 'doubling', 'full', *RANDOM)
ARMS = (*ADAPT, 'local', 'half', 'age', 'kr')
GOLD = np.arange(8).repeat(2)


def banks(seed, native, other):
    if native.shape != (8, 36, 2048) or other.shape != (8, 10, 2048):
        raise ValueError('unexpected KZ data')
    order = Random(f'ks-{seed}').sample(range(8), 8)
    a, b = ks.kl.teach(native[:, :10])[order], ks.kl.teach(other)[order]
    return {name: (identity(bank), bank) for name, bank in
            [('all', a), ('half', np.vstack((a[:4], b[4:]))), ('none', b)]}


@dataclass
class Frame:
    batch: np.ndarray
    key: str
    context: list
    heads: dict
    picks: dict
    forecasts: dict


def prepare(t, state, batch, source, policies, history, model):
    key, bank = source
    x = ks.kr.prepare(state.lessons, state, bank)
    picks = {(p, a): policies[a].choose([x], p)[0] for p in PRICES for a in ('learned', 'age')}
    heads = {j: ks.kr.compile_one(kz.METHODS[j], state.lessons, state, bank, model)
             for j in sorted({0, kz.HALF, *picks.values()})}
    eligible = not np.array_equal(heads[0], heads[kz.HALF])
    forecasts = {p: history.forecast(t, x, p) if eligible else None for p in PRICES}
    return Frame(batch, key, x, heads, picks, forecasts)


def effects(own, other):
    hit, alt = own == GOLD, other == GOLD
    return int((~hit & alt).sum()), int((hit & ~alt).sum())


def audit(frame, reference):
    """Independent integer arithmetic. Never used for feedback."""
    x = frame.batch.astype(np.int64)
    answers = {j: (x @ w.astype(np.int64).T).argmax(axis=1) for j, w in frame.heads.items()}
    if reference is not None:
        picks = [frame.picks[p, a] for p in PRICES for a in ('learned', 'age')]
        if (reference['x'] != frame.context or picks != [reference['picks'][i] for i in (0, 1, 3, 4)]
                or reference['own'] != int((answers[0] == GOLD).sum())
                or any(ks.kl.jo.stamp(frame.heads[j]) != reference['heads'][j]
                       or list(effects(answers[0], y)) != reference['effects'][j]
                       for j, y in answers.items())):
            raise ArithmeticError('KZ differs from bound KS evidence')
    return answers


def issue(frame, first, second, stats):
    """All charged work enters through here, including hidden comparisons."""
    def call(method):
        y = predict(frame.batch, frame.heads[method])[0]
        if y.shape != (kz.BATCH,):
            raise ArithmeticError('incomplete KZ answer')
        stats['observed'] += len(y)
        return y

    actual = call(first)
    if second is None:
        return actual, None
    extra = call(second)
    stats['extra'] += len(extra)
    return actual, extra


class Stream:
    """One budget comparison across simultaneous schools, isolated by price and lag."""

    def __init__(self, profile, price, lag, size):
        self.profile, self.price, self.lag = profile, price, lag
        self.leases = [kz.Lease() for _ in range(size)]
        self.gates = {a: [kz.Gate('random' if a in RANDOM else a, lag, price)
                          for _ in self.leases] for a in ADAPT}
        self.pending = {}
        self.stats = {a: [Counter(extra=0, stale=0, credited=0, blocked=0)
                          for _ in self.leases] for a in ARMS}

    def step(self, t, frames):
        until = 6 if self.profile == 'expiry' else kz.ROUNDS
        keys = [lease.admit(t, f.key, until=until, recall=self.profile == 'recall' and t == 6)
                for lease, f in zip(self.leases, frames, strict=True)]
        forecasts = [f.forecasts[self.price] if k else None
                     for f, k in zip(frames, keys, strict=True)]
        eligible = [i for i, x in enumerate(forecasts) if x is not None]
        quota = 0
        # The random controls receive only the current count, before any answers.
        actions = {}
        for a in ADAPT:
            chosen = set()
            if a in RANDOM:
                chosen = set(Random(f'kz-{a}-{t}').sample(eligible, quota))
            choices = [gate.decide(t, keys[i], forecasts[i], until=until, sample=i in chosen)
                       for i, gate in enumerate(self.gates[a])]
            actions[a] = choices
            if a == 'learned':
                quota = sum(d.check for d in choices)
            elif a in RANDOM and sum(d.check for d in choices) != quota:
                raise ArithmeticError('unequal KZ budget')
        live = []
        for i, frame in enumerate(frames):
            for a in ARMS:
                second = None
                if a in ADAPT:
                    d = actions[a][i]
                    first = kz.HALF if d.use else 0
                    if d.check:
                        second = 0 if d.use else kz.HALF
                elif a == 'local' or keys[i] is None:
                    first = 0
                elif a == 'half':
                    first = kz.HALF
                else:
                    first = frame.picks[self.price, 'learned' if a == 'kr' else 'age']
                if self.profile in ('recall', 'expiry') and t >= 6:
                    if keys[i] is not None or first or second is not None:
                        raise ArithmeticError('retired source used')
                    self.stats[a][i]['blocked'] += kz.BATCH
                answer, extra = issue(frame, first, second, self.stats[a][i])
                live.append((a, i, first, answer, second, extra))
                if second is not None:
                    # Snapshots from paid calls only. No truth or audit answer is queued.
                    self.pending[t, a, i] = (extra, answer) if first else (answer, extra)

        for a in ADAPT:
            for i, gate in enumerate(self.gates[a]):
                pair = self.pending.pop((t - self.lag, a, i), None)
                if pair is not None:
                    credited = gate.feedback(t - self.lag, *effects(*pair))
                    self.stats[a][i]['credited' if credited else 'stale'] += 1
        return live

    def tally(self, live, audits):
        for a, i, first, answer, second, extra in live:
            ref = audits[i]
            if (not np.array_equal(ref[first], answer) or second is not None
                    and not np.array_equal(ref[second], extra)):
                raise ArithmeticError('incorrect live KZ prediction')
            r, h = effects(ref[0], answer)
            s = self.stats[a][i]
            s.update(n=len(answer), correct=int((answer == GOLD).sum()), repairs=r, harms=h,
                     assisted=kz.BATCH * int(first != 0))

    def close(self):
        for a, gates in self.gates.items():
            for i, gate in enumerate(gates):
                s = self.stats[a][i]
                late = gate.close()
                if late != sum(k[1:] == (a, i) for k in self.pending):
                    raise ArithmeticError('lost KZ feedback')
                s['stale'] += late
                if (s['credited'] + s['stale']) * kz.BATCH != s['extra']:
                    raise ArithmeticError('unaccounted KZ query')
        self.pending.clear()
        for scores in self.stats.values():
            for s, base in zip(scores, self.stats['local'], strict=True):
                if (s['observed'] != s['n'] + s['extra'] or s['n'] != kz.BATCH * kz.ROUNDS
                        or s['correct'] - base['correct'] != s['repairs'] - s['harms']):
                    raise ArithmeticError('unbalanced KZ ledger')
                s['net64'] = 64 * (s['repairs'] - self.price * s['harms']) - s['extra']


def summaries(streams, price, lag):
    group = {name: streams[name, price, lag].stats for name in PROFILES}
    size = len(group['all']['local'])
    by_school = {a: [sum(group[k][a][i]['net64'] for k in PRIMARY) for i in range(size)]
                 for a in ARMS}
    combine = {a: (a,) for a in ARMS if a not in RANDOM} | {'random': RANDOM}
    result = {}
    for name, arms in combine.items():
        n = len(arms)
        # Exact denominator n, including negative balances (Counter + drops negatives).
        delta = [n * v - sum(by_school[a][i] for a in arms)
                 for i, v in enumerate(by_school['learned'])]
        totals = Counter()
        for k in PRIMARY:
            for a in arms:
                for s in group[k][a]:
                    totals.update(s)
        result[name] = dict(totals=dict(totals), repetitions=n,
                            delta64=sum(delta), wins=sum(d > 0 for d in delta),
                            losses=sum(d < 0 for d in delta), rest64=sum(sorted(delta)[:-2]))
    values = [sum(by_school[a]) for a in RANDOM]
    result['random']['range64'] = [min(values), max(values)]
    if result['random']['totals'].get('extra', 0) != len(RANDOM) * result['learned']['totals'].get('extra', 0):
        raise ArithmeticError('random control budget mismatch')
    details = {}
    for k, scores in group.items():
        totals = Counter()
        for s in scores['learned']:
            totals.update(s)
        details[k] = dict(totals)
    return dict(price=price, delay=lag, primary=result, learned_by_profile=details)


def experiment(native, other, policies, history, model, references):
    sources = [banks(28300 + j, a, b) for j, (a, b) in enumerate(zip(native, other, strict=True))]
    streams = {args: Stream(*args, len(sources)) for args in product(PROFILES, PRICES, LAGS)}
    audits = 0
    for t in range(kz.ROUNDS):
        n = 12 + 2 * t
        panels = {m: [] for m in ks.kl.MODES}
        for j, source in enumerate(sources):
            state = ks.kl.jy.Local.fit(native[j, :, 10:n])
            batch = native[j, :, n:n + 2].reshape(-1, 2048)
            for mode in panels:
                panels[mode].append(prepare(t, state, batch, source[mode], policies, history, model))
        modes = dict(all='all', half='half', none='none', rise='none' if t < 6 else 'all',
                     fall='all' if t < 6 else 'none', recall='all', expiry='all')
        live = {k: s.step(t, panels[modes[k[0]]]) for k, s in streams.items()}
        checked = {}
        for m, frames in panels.items():
            checked[m] = [audit(f, None if references is None else references[28300 + j, t, m])
                          for j, f in enumerate(frames)]
            audits += sum(len(y) for ref in checked[m] for y in ref.values())
        for k, s in streams.items():
            s.tally(live[k], checked[modes[k[0]]])
    observed = 0
    for stream in streams.values():
        stream.close()
        observed += sum(s['observed'] for scores in stream.stats.values() for s in scores)
    return dict(audit_predictions=audits, observed_predictions=observed,
                comparisons=[summaries(streams, p, d) for p, d in product(PRICES, LAGS)])


def run(directory):
    raw = KR.read_bytes()
    policies = ks.policies(raw)
    history = kz.History(json.loads(raw)['rows'])
    model = ks.kl.kd.load(ks.kl.kd.ARCHIVE / 'kd_fit.json')
    archive = KR.with_name('ks.json').read_bytes()
    if ks.kl.jo.digest(archive) != KS:
        raise ValueError('unexpected KS evidence')
    manifest, native, other = ks.pools.build(directory)
    source = json.loads(archive)
    if source['data'] != manifest or source['kr'] != ks.KR:
        raise ValueError('incompatible KS development inputs')
    refs = {(r['seed'], r['t'], r['mode']): r for r in source['rows']}
    if len(native) != 16 or len(other) != 16 or len(refs) != 576:
        raise ValueError('incomplete KS comparison')
    result = experiment(native, other, policies, history, model, refs)
    return dict(schema='vw-query-1', published=0, ks=KS, kr=ks.KR, schools=16,
                questions=3072, **result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('originals', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error('output already exists')
    data = ks.kl.jo.wire(run(args.originals))
    with args.output.open('xb') as f:
        f.write(data + b'\n')


if __name__ == '__main__':
    main()
