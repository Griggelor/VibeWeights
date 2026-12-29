"""Fresh GE follow-up. Every source is marginally uninformative."""
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import bridge11ge as method, local11gd as gd, transfer11ge as ge
from vibeweights.assess11fa import encode, pin
from vibeweights.meaning11ft import ACTIONS, fit

if __package__:
    from . import transfer11ge as lab
else:
    import transfer11ge as lab

ft, fz, fz_study = lab.ft, lab.fz, lab.lab
WORDS = gd.WORDS
STARTS = range(14033, 14545)
WORLDS = ('shared', 'independent')
ARMS = gd.ARMS + ('explore',) + method.ARMS


def curriculum(seed, explore):
    missing, *seen = Random(f'bridge-gap-{seed}').sample(WORDS, 4)
    order = seen*6
    if explore:
        order[-4:] = [missing]*4
    return missing, order


def teacher(seed, source, world):
    if world not in WORLDS or source not in lab.ORIGINS:
        raise ValueError('unknown source or world')
    rng = Random(f'bridge-correlation-{seed}-{source}')
    strong = rng.randrange(2)
    threshold = 5 if world == 'independent' else (8 if strong else 2)
    return [v ^ (rng.randrange(10) >= threshold) for v in lab.preferences(seed, None, 0)]


def paid(host, seed, stage, prior, order, world=None, offset=0, stop=None):
    """The host draws the world. The learner receives the paid action only."""
    school = ft.bind(host, ['bridge', seed, stage, world])
    # Same 18 contact slots and exploratory choices for both local curricula.
    channel = stage if stage in lab.ORIGINS else 'own'
    rng = Random(f'bridge-scene-{seed}-{channel}')
    ask = Random(f'bridge-choice-{seed}-{channel}')
    role = lab.roles(seed)
    records, cost = [], 0
    for i, word in enumerate(order[:stop]):
        j = WORDS.index(word)
        hot = prior[j] ^ (rng.randrange(8) == 0)
        truth = tuple(rng.randrange(4) != 0 for _ in ACTIONS)
        action = ask.choice(ACTIONS)
        if i < offset:
            continue
        anchor = ft.ANCHORS[i % 2]
        hint = word+' '+gd.TIMES[j//2]
        case = (anchor, ft.TRAIN[i//2], hint, hot, truth)
        payoff, _, _, charge = fz_study.apply_one(school, case, role[anchor], action, False)
        records.append((hint, action, payoff))
        cost += charge
    ft.require(cost == 2*len(order[offset:stop]), 'incorrect teaching cost')
    return tuple(records)


def receive(host, seed, world, prior):
    ft.require(len(lab.ORIGINS) == 2 and len(set(lab.ORIGINS)) == 2, 'expected distinct sources')
    receiver = ge.Receiver(token_urlsafe(24), prior)
    packets = []
    for source in lab.ORIGINS:
        lessons = paid(host, seed, source, teacher(seed, source, world), WORDS*8, world)
        payload = ge.wire(fit(lessons)[0], WORDS)
        stamp = receiver.approve('receive', source, WORDS, payload.hex())
        receiver = receiver.receive(source, WORDS, payload, stamp)
        packets.append(payload)
    ft.require(len(packets) == 2 and sum(map(len, packets)) == 16, 'wrong transfer cost')
    return receiver, b''.join(packets).hex()


def choice(receiver, missing, block, local):
    approval = receiver.approve('bridge', missing, block, local)
    return method.decide(receiver, missing, block, local, approval)


def combine(receiver, missing, block, local, targeted):
    # Reopen the confirmed snapshot. Deleting either whole source must
    # preserve the independently admitted contribution from the other.
    ft.require(len(receiver.entries) == 8 and len({e[0] for e in receiver.entries}) == 2
               and not receiver.retired, 'expected two complete sources before withdrawal')
    data = receiver.pack()
    restored = ge.Receiver.restore(data, pin(data))
    values, support = choice(restored, missing, block, local['vote'])
    residual = 0
    for source in lab.ORIGINS:
        remaining = restored
        for word in WORDS:
            remaining = remaining.withdraw(source, word)
        part, other = choice(remaining, missing, block, local['vote'])
        ft.require(other == tuple(t for t in support if t[0] != source), 'changed other source')
        residual += part['selected']
    ft.require(residual == values['selected'], 'cross-source dependency')
    heads = [fz.Receiver(local[arm]).head() for arm in gd.ARMS]
    heads.append(fz.Receiver(targeted).head())
    for arm in method.ARMS:
        scores = dict(local['vote'])
        scores[missing] = values[arm]*125000
        heads.append(fz.Receiver(fz.rows(scores)).head())
    job = ([(head.decode(), pin(head)) for head in heads], lab.HINTS)
    return job, [[a, b] for _, a, b in support], [values[name] for name in method.ARMS]


def prepare(host, seed, model):
    missing, order = curriculum(seed, False)
    own = lab.preferences(seed, None, 0)
    first = paid(host, seed, 'regular', own, order, stop=6)
    initial = lab.scores(first, model)['vote']
    offers = [receive(host, seed, world, initial) for world in WORLDS]
    block = paid(host, seed, 'regular', own, order, offset=6)
    local = lab.scores(first+block, model)
    _, alternate = curriculum(seed, True)
    direct = paid(host, seed, 'explore', own, alternate)
    target = lab.scores(direct, model)['vote']
    ft.require(len(first) == 6 and len(block) == 12 and len(direct) == 18, 'unequal teaching')
    for world, (receiver, raw) in zip(WORLDS, offers, strict=True):
        job, counts, values = combine(receiver, missing, block, local, target)
        yield job, [seed, world, WORDS.index(missing), raw, counts, values]


def delta(values):
    return [sum(values), sum(v > 0 for v in values), sum(v < 0 for v in values),
            min(values), max(values), sum(v*v for v in values)]


def summary(rows):
    results, changes = {}, {}
    pairs = {}
    for row in rows:
        seed, world = row[:2]
        if (type(seed) is not int or seed not in STARTS or world not in WORLDS
                or world in pairs.setdefault(seed, {})):
            raise ValueError('duplicate or unknown world')
        pairs[seed][world] = row
    if not pairs or any(len(group) != len(WORLDS) for group in pairs.values()):
        raise ValueError('unpaired worlds')
    for shared, independent in ((p['shared'], p['independent']) for p in pairs.values()):
        ft.require(shared[2] == independent[2] and shared[7] == independent[7]
                   and shared[8][:9] == independent[8][:9], 'changed local reference')
    for world in WORLDS:
        group = [pairs[s][world] for s in sorted(pairs)]
        targeted, familiar = [], []
        for r in group:
            focal = sum(31 << (5*j) for j in range(r[2], 16, 4))
            totals = [int(x, 16) for x in r[8]]
            targeted.append([(x & focal).bit_count() for x in totals])
            familiar.append([(x & ~focal).bit_count() for x in totals])
            ft.require((totals[-1] ^ totals[ARMS.index('vote')]) & ~focal == 0,
                       'changed familiar application')
        controls = {arm: delta([v[-1]-v[i] for v in targeted]) for i, arm in enumerate(ARMS[:-1])}
        results[world] = dict(gap=list(map(sum, zip(*targeted, strict=True))),
                              known=list(map(sum, zip(*familiar, strict=True))), diffs=controls,
                              gained=sum(int(r[-2], 16).bit_count() for r in group),
                              dropped=sum(int(r[-1], 16).bit_count() for r in group))
        changes[world] = [v[-1]-v[ARMS.index('vote')] for v in targeted]
    paired = delta([x-y for x, y in zip(*(changes[w] for w in WORLDS), strict=True)])
    primary = results['shared']
    better = {name: d[0] > 0 and d[1] > d[2] for name, d in primary['diffs'].items()}
    direct = better.pop('explore')
    passed = all(better.values()) and paired[0] > 0
    return results, paired, passed, passed and direct


def run(starts=STARTS):
    if (type(starts) not in (tuple, list, range) or not starts
            or any(type(s) is not int or s not in STARTS for s in starts)
            or len(set(starts)) != len(starts)):
        raise ValueError('invalid bridge starts')
    model, best, gd_pin = lab.reference()
    ft.require(best == 'vote', 'changed basis')
    hosts = [ft.restore(ft.snapshot(reverse)) for reverse in (False, True)]
    before = [fz_study.protected(h) for h in hosts]
    jobs, rows = [], []
    for seed in starts:
        for job, row in prepare(hosts[seed % 2], seed, model):
            jobs.append(job)
            rows.append(row)
    plans, replay = fz_study.restart(jobs)
    isolated, separate = fz_study.restart([([heads[-1]], hints) for heads, hints in jobs])
    ft.require(isolated == [[plan[-1]] for plan in plans], 'cross-arm dependency')
    for row, plan in zip(rows, plans, strict=True):
        seed = row[0]
        ft.require(all(a == b for j, (a, b) in enumerate(zip(plan[-1], plan[ARMS.index(best)], strict=True))
                       if j % 4 != row[2]), 'changed known choice')
        row.extend(lab.evaluate(hosts[seed % 2], seed, plan, best, ARMS))
    ft.require(before == [fz_study.protected(h) for h in hosts], 'changed old FH decision')
    result, paired, passed, direct = summary(rows)
    return dict(schema='vw-ge-bridge-1', arms=ARMS, basis=best, gd=gd_pin,
                fields=['seed', 'world', 'gap', 'packets', 'evidence', 'weights', 'choices',
                        'possible', 'hits', 'gained', 'dropped'],
                cost=dict(each_donor=64, own=36, payload=16, exam=32),
                replay=replay, isolated=separate, rows=rows, summary=result, paired=paired,
                passed=passed, beats_exploration_too=direct)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: bridge11ge.py')
    print(encode(run()).decode())
