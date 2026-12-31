"""Checked delayed reports against ordinary IF teaching at the same price."""
from base64 import b64encode
from collections import Counter
from fractions import Fraction
from random import Random
import sys
from zlib import compress

from vibeweights.budget11jf import Channel, CHECKED
from vibeweights.specialists11gh import wire

if __package__:
    from . import query11iu as q
else:
    import query11iu as q

ARMS = CHECKED + ('if', 'error', 'demand', 'if3', 'error3', 'demand3')
LEVELS = ('eighth', 'half', 'break', 'recover', 'copy')
W = q.W


def faults(seed, family, world, level, index):
    rng = Random(f'jf-reply-{seed}-{family}-{world}')
    a, b = {'eighth': (1, 1), 'half': (4, 4), 'break': (1, 4), 'recover': (4, 1),
            'copy': (1, 4)}[level]
    hits = [rng.randrange(8) < (a if index < 16 else b) for _ in range(3)]
    if level == 'copy':
        hits[1] = hits[0]
    return hits


def planned(seed, states, demand, pools):
    offers = q.offers(states, demand, pools)
    error = sorted(offers, key=lambda o: (-o.state.signals[9], o.state.word))
    busy = sorted(offers, key=lambda o: -demand[o.state.word])
    random = Random(f'jf-order-{seed}').sample(offers, 3)
    return dict.fromkeys(CHECKED, busy[:1]) | dict(
        error=error[:1], demand=busy[:1], if3=random, error3=error[:3], demand3=busy[:3],
        **{'if': []})


def apply(arm, options, pools, channel, index, copied, receive, base):
    """No clean target, fault flag or evaluation result enters a decision."""
    bank, notes, verdict, outstanding = dict(base), [], None, None
    for j, offer in enumerate(options):
        state = offer.state
        word = state.word
        x = pools[word][0] if arm == 'if3' else offer.question
        question = q.iu.Question(state, x)
        ticket = question.ticket
        bit = receive(word, ticket, j)
        accepted = True
        if arm in CHECKED:
            second = receive(word, ticket, 1)
            verdict = channel.commit(index, bit, second, copy=copied)
            accepted = verdict.accept
            outstanding = word, ticket
        bank[word] = question.settle(ticket, bit if accepted else None)
        if not accepted and bank[word] != base[word]:
            raise ArithmeticError('rejected contact changed IF')
        notes.append([W.index(word), q.ht.bits(v > 0 for v in x), int(bit), int(accepted)])
    return q.ht.lab.t.Head.build(bank), notes, verdict, outstanding


def trial(seed, family, world, index, prep, beta, channels):
    pools, _ = q.reserve(seed, prep)
    goal, _, lessons = q.lab.stream(seed, family, world, prep)
    states, actions = q.lab.learn(prep, lessons, beta)
    if sum(map(len, lessons.values())) != 40:
        raise ArithmeticError('wrong HY prefix')
    base = {s.word: s.bank for s in states}
    truth = q.teacher(goal)
    orders = planned(seed, states, prep[0][3], pools)
    exam = prep[0][-1]
    rare = W.index(prep[4])
    trace, scores = [], {}
    for level in LEVELS:
        errors = faults(seed, family, world, level, index)
        logs, scores[level] = [], {}
        for arm in ARMS:
            bills = []

            def receive(w, ticket, position):
                if position != len(bills):
                    raise ValueError('repeated or missing bill')
                bills.append(int(truth(w, ticket) != errors[position]))
                return bool(bills[-1])

            channel = channels[level].get(arm)
            model, notes, verdict, outstanding = apply(
                arm, orders[arm], pools, channel, index, level == 'copy', receive, base)
            extra, revision = Counter(), []
            if verdict is not None:
                resolution = truth(*outstanding)
                bills.append(int(resolution))
                channel.resolve(verdict, resolution)
                p = verdict.probability
                revision = [p.numerator, p.denominator]
                correct = verdict.first == resolution
                extra.update(agreed=int(verdict.agree), late=1)
                if verdict.agree:
                    extra['sse'] = (p-correct)**2
            if len(bills) != {'if': 0, 'demand': 1, 'error': 1}.get(arm, 3):
                raise ArithmeticError('wrong paid count')
            result = model.solve(exam)
            hits = [a == int(q.dot(goal[w], x) < 0) for a, (w, x) in zip(result, exam, strict=True)]
            mask = q.ht.bits(hits)
            extra.update(jobs=sum(all(hits[i:i+3]) for i in range(24, 96, 3)),
                         single=sum(hits[:24]), rare=sum(hits[6*rare:6*rare+6]),
                         paid=len(bills), accepted=sum(n[3] for n in notes),
                         wrong=sum(n[3]*errors[j] for j, n in enumerate(notes)))
            logs.append([notes, bills, revision, f'{mask:024x}'])
            scores[level][arm] = extra
        trace.append([q.ht.bits(errors), logs])
    return [seed, family, world, rare, actions, trace], scores


def totals(samples):
    counts = {a: Counter() for a in ARMS}
    for scores in samples:
        for a in ARMS:
            counts[a].update(scores[a])
    return counts


def summarize(blocks):
    def group(levels, start=0, stop=32):
        return [totals(s[level] for s in b[start:stop] for level in levels) for b in blocks]

    def show(items):
        result = totals(items)
        for a in CHECKED:
            c = result[a]
            n = c['agreed']
            error = c.pop('sse', Fraction())
            c['brier_ppm'] = round(error*10**6/n) if n else None
        return result

    def compare(levels):
        samples = group(levels)
        differences = {}
        for a in ARMS[1:]:
            changes = sorted(s['recent']['jobs']-s[a]['jobs'] for s in samples)
            differences[a] = [sum(changes), sum(d > 0 for d in changes), sum(d < 0 for d in changes),
                              sum(changes[:-2])]
        counts = show(samples)
        passed = all(d > 0 and w > l and t > 0 for d, w, l, t in differences.values())
        return dict(totals=counts, differences=differences,
                    passed=passed and counts['recent']['rare'] >= counts['if']['rare'])

    phases = {level: [show(group([level], k, k+16)) for k in (0, 16)] for level in LEVELS}
    post = totals(group(('break', 'recover'), 16))
    n = post['recent']['agreed']
    passed = n > 0 and post['recent']['sse'] < min(Fraction(n, 4), post['all']['sse'])
    return dict(independent=compare(LEVELS[:-1]), copies=compare(LEVELS[-1:]), phases=phases,
                post=show([post]), calibrated=passed)


def block(g, beta):
    if type(g) is not int or g not in (*range(20), -1):
        raise ValueError('unassigned start block')
    trace, samples = [], []
    channels = {level: {a: Channel(a) for a in CHECKED} for level in LEVELS}
    for j in range(8):
        seed = 27340+8*g+j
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
    blobs, blocks = zip(*(block(g, beta) for g in range(20)), strict=True)
    return dict(schema='vw-reliability-jf-1', published=0, arms=ARMS, levels=LEVELS,
                blocks=blobs, results=summarize(blocks))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
