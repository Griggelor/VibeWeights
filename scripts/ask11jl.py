"""Pay for a confirmation, an additional lesson or a delayed resolution."""
from base64 import b64encode
from collections import Counter
from fractions import Fraction
from random import Random
import sys
from zlib import compress

from vibeweights import choice11jl as jl
from vibeweights.specialists11gh import wire

if __package__:
    from . import reliability11jf as prev
else:
    import reliability11jf as prev

q, W = prev.q, prev.W
LEVELS = prev.LEVELS+('missing',)
ARMS = jl.CHECKED+('error3', 'demand3', 'error', 'if')


def faults(seed, family, world, level, index):
    rng = Random(f'jl-reply-{seed}-{family}-{world}')
    a, b = {'eighth': (1, 1), 'half': (4, 4), 'break': (1, 4), 'recover': (4, 1),
            'copy': (1, 4), 'missing': (1, 4)}[level]
    errors = [rng.randrange(8) < (a if index < 16 else b) for _ in range(3)]
    if level == 'copy':
        errors[1] = errors[0]
    return [None if level == 'missing' and rng.randrange(4) == 0 else v for v in errors]


def trial(seed, family, world, index, prep, beta, channels):
    pools, _ = q.reserve(seed, prep)
    goal, _, lessons = q.lab.stream(seed, family, world, prep)
    states, actions = q.lab.learn(prep, lessons, beta)
    if sum(map(len, lessons.values())) != 40:
        raise ArithmeticError('wrong HY prefix')
    base = {s.word: s.bank for s in states}
    orders = prev.planned(seed, states, prep[0][3], pools)
    exam = prep[0][-1]
    rare = W.index(prep[4])
    trace, scores = [], {}
    # Identical interventions from the same immutable prefix share only computation.
    # No channel gets another policy's answer or feedback.
    cache = {}

    def updated(offer, bit):
        word = offer.state.word
        key = word, offer.question, bit
        if key not in cache:
            question = q.iu.Question(offer.state, offer.question)
            cache[key] = question.settle(question.ticket, bit)
            if bit is None and cache[key] != base[word]:
                raise ArithmeticError('abstention changed IF')
        return cache[key]

    def correct(offer):
        word, x = offer.state.word, offer.question
        return (q.dot(base[word], x) < 0) == (q.dot(goal[word], x) < 0)

    for level in LEVELS:
        errors = faults(seed, family, world, level, index)
        logs, scores[level] = [], {}
        for arm in ARMS:
            c, bank, revision = Counter(), dict(base), []
            channel = channels[level].get(arm)
            if channel:
                plan = channel.plan(index)
                offers = orders['demand3' if arm == 'jf' else 'error3']
                options = offers[:1]*2 if plan.repeat else offers[:2]
            else:
                options = orders[arm]
            replies = tuple(None if errors[j] is None else correct(o) != errors[j]
                            for j, o in enumerate(options))
            bills = list(replies)
            if channel:
                decision = channel.decide(plan, *replies, copy=level == 'copy' and plan.repeat)
                updates = decision.lessons
                p = plan.probability
                revision = [p.numerator, p.denominator]
                c.update(repeat=int(plan.repeat), late=1)
            else:
                updates = replies
            targets = options[:len(updates)]
            if len({o.state.word for o in targets}) != len(targets):
                raise ArithmeticError('duplicate IF lesson')
            for o, bit in zip(targets, updates, strict=True):
                bank[o.state.word] = updated(o, bit)
            head = q.ht.lab.t.Head.build(bank)
            if channel:
                resolution = correct(options[0])
                bills.append(resolution)
                channel.resolve(decision, resolution)
                if decision.first is not None:
                    c.update(observed=1, sse=(p-int(decision.first == resolution))**2)
            result = head.solve(exam)
            hits = [a == int(q.dot(goal[w], x) < 0) for a, (w, x) in zip(result, exam, strict=True)]
            if len(bills) != {'if': 0, 'error': 1}.get(arm, 3):
                raise ArithmeticError('wrong paid count')
            c.update(jobs=sum(all(hits[i:i+3]) for i in range(24, 96, 3)),
                     single=sum(hits[:24]), rare=sum(hits[6*rare:6*rare+6]),
                     paid=len(bills), missing=bills.count(None),
                     accepted=sum(v is not None for v in updates),
                     wrong=sum(v is not None and v != correct(o)
                               for o, v in zip(targets, updates, strict=True)))
            questions = [[W.index(o.state.word), q.ht.bits(v > 0 for v in o.question)] for o in options]
            logs.append([questions, bills, updates, revision, f'{q.ht.bits(hits):024x}'])
            scores[level][arm] = c
        trace.append([errors, logs])
    return [seed, family, world, rare, actions, trace], scores


def summarize(blocks):
    def group(levels, start=0, stop=32):
        groups = []
        for b in blocks:
            arm = {a: Counter() for a in ARMS}
            for row in b[start:stop]:
                for level in levels:
                    for key in ARMS:
                        arm[key].update(row[level][key])
            groups.append(arm)
        return groups

    def show(items):
        totals = {a: Counter() for a in ARMS}
        for sample in items:
            for a in ARMS:
                totals[a].update(sample[a])
        for a in jl.CHECKED:
            c = totals[a]
            n = c['observed']
            error = c.pop('sse', Fraction())
            c['brier_ppm'] = round(error*10**6/n) if n else None
        return totals

    def compare(levels):
        samples = group(levels)
        differences = {}
        for a in ARMS[1:]:
            changes = sorted(s['filter']['jobs']-s[a]['jobs'] for s in samples)
            differences[a] = [sum(changes), sum(d > 0 for d in changes), sum(d < 0 for d in changes),
                              sum(changes[:-2])]
        counts = show(samples)
        passed = all(d > 0 and w > l and t > 0 for d, w, l, t in differences.values())
        return dict(totals=counts, differences=differences,
                    passed=passed and counts['filter']['rare'] >= counts['if']['rare'])

    phases = {level: [show(group([level], k, k+16)) for k in (0, 16)] for level in LEVELS}
    post = group(('break', 'recover'), 16)
    n = sum(s['filter']['observed'] for s in post)
    a, b, c = [sum(s[k]['sse'] for s in post) for k in ARMS[:3]]
    return dict(independent=compare(LEVELS[:4]), copies=compare(['copy']), missing=compare(['missing']),
                phases=phases, post=show(post), calibrated=n > 0 and a < min(Fraction(n, 4), b, c))


def block(g, beta):
    if type(g) is not int or g not in range(-1, 16):
        raise ValueError('unassigned JL start block')
    trace, samples = [], []
    channels = {level: {a: jl.Channel(a) for a in jl.CHECKED} for level in LEVELS}
    for j in range(8):
        seed = 72008+8*g+j
        for f in q.lab.FAMILIES:
            prep = q.ht.prepare(seed, f)
            for k in (0, 4):
                world = q.lab.WORLDS[(j+k) % 8]
                entry, scores = trial(seed, f, world, len(trace), prep, beta, channels)
                trace.append(entry)
                samples.append(scores)
    return b64encode(compress(wire(trace), 9)).decode(), samples


def run():
    beta = q.ht.lab.coefficients()
    blobs, blocks = zip(*(block(g, beta) for g in range(16)), strict=True)
    return dict(schema='vw-ask-jl-1', published=0, arms=ARMS, levels=LEVELS,
                blocks=blobs, results=summarize(blocks))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
