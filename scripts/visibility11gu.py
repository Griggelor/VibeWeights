"""Matched FT worlds with indistinguishable histories of paid visible counts."""
from dataclasses import replace
from random import Random
import sys

from vibeweights import visibility11gu as gu
from vibeweights.assess11fa import encode, pin

if __package__:
    from . import inquiry11gs as lab
else:
    import inquiry11gs as lab

gg, ft, WORDS, ACTIONS = lab.gg, lab.ft, lab.WORDS, lab.ACTIONS
WORLDS = ('constant', 'visibility', 'truth', 'demand')
ARMS = ('chosen', 'blind', 'full', 'short', 'always', 'opposite', 'withdrawn')
SERIES = range(32)
FIRST = 15761
UNIT = 1000000


def settings(series, t, world):
    if (type(series) is not int or series not in SERIES or type(t) is not int
            or not 0 <= t < 16 or world not in WORLDS):
        raise ValueError('unknown run')
    d = tuple(Random(f'gu-need-{series}').sample([1,1,2,4], 4))
    if t >= 8 and world == 'demand':
        # Move the most frequent activity to a previously rare slot.
        j, k = d.index(4), d.index(1)
        d = tuple(d[k] if i == j else d[j] if i == k else n for i, n in enumerate(d))
    return d, (2 if t >= 8 and world == 'visibility' else 4,
               2 if t >= 8 and world == 'truth' else 4)


def sample(u, p, q):
    # The joint event has the same prefix for (p,q) and (q,p).
    seen = u < 5*p
    valid = u < p*q if seen else u < 5*p+(5-p)*q
    return seen, valid


def case(seed, word, visit, slot, recommendation, rates, exam):
    base = gg.scene(seed, word, visit, slot, 'both', exam)
    rng = Random(f'gu-{seed}-{word}-{visit}-{exam}')
    hot = rng.randrange(2)
    sizes = rng.randrange(4,6), rng.randrange(1,4)
    results = [sample(rng.randrange(25), *pq) for pq in (rates, (4,3))]
    if recommendation:
        results.reverse()
    return replace(base, hot=hot, sizes=sizes[::-1] if hot else sizes,
                   truth=tuple(v for _, v in results), visibility=tuple((s,)*5 for s, _ in results))


def teach(host, seed, votes, rates):
    indicators, counts, opposite = [], [], []
    for slot, w in enumerate(WORDS*2):
        j = slot % 4
        side = slot//4
        a = votes[j] ^ side
        c = case(seed, w, side, slot, votes[j], rates, False)
        _, visible = gg.apply(host, gg.roles(seed)[c.anchor], c, ACTIONS[a], False)
        indicators.append(c.visibility[a][0])
        counts.append(visible)
        if side:
            opposite.append(1-2*a)
    return gu.Report(tuple(indicators), tuple(counts)), tuple(opposite)


def heads(local, donor, accept):
    heads = []
    for use in accept:
        layers = tuple(lab.gs.Layer(local, i, v or 1) if use else lab.gs.Layer(local, None, None)
                       for i, v in enumerate(donor))
        heads.append(tuple(layer.apply()[i] for i, layer in enumerate(layers)))
        if len(heads) == 1:
            removed = tuple((layer.withdraw(i) if use else layer).apply()[i]
                            for i, layer in enumerate(layers))
    ft.require(removed == local == heads[-1], 'residual contribution')
    return heads+[removed]


def bits(row):
    return sum(int(a) << i for i, a in enumerate(row))


def prepare(copies, series, head):
    source = 500000+series
    donor = lab.values(head, gg.lessons(copies[source%2], source, 'both'))
    votes = tuple(int(v < 0) for v in donor)
    histories = {name: () for name in WORLDS}
    for t in range(16):
        seed = FIRST+16*series+t
        for name in WORLDS:
            demand, rates = settings(series, t, name)
            host = ft.bind(copies[seed%2], ['gu-teach',seed,name])
            report, local = teach(host, seed, votes, rates)
            histories[name] += (report,)
            windows, estimates, accept = gu.decide(histories[name])
            if name == 'truth':
                ft.require(histories['visibility'][-1].counts == report.counts, 'raw counts diverged')
            vectors = heads(local, donor, accept)
            jobs = [lab.job(v, demand) for v in vectors]
            order = lab.go.gk.order(demand)
            plans = [[int(v[WORDS.index(w)] < 0) for w in order] for v in vectors]
            accuracy = [[round(UNIT*x) for x in row[0]] for row in estimates]
            record = [seed,name,demand,bits(votes),bits(report.seen),report.counts,
                      bits(windows),bits(accept),accuracy]
            yield record,jobs,plans


def score(copies, record, plans):
    seed, name, demand, directions = record[:4]
    lab.go.validate(plans, len(ARMS))
    _, rates = settings(*divmod(seed-FIRST,16),name)
    school = ft.bind(copies[seed%2], ['gu-uses',seed,name])
    actual, rare = [0,0], [0,0]
    order = lab.go.gk.order(demand)
    for slot, w in enumerate(order):
        i = WORDS.index(w)
        vote = (directions >> i)&1
        c = case(seed,w,order[:slot].count(w),slot,vote,rates,True)
        # Both unconditional reference arms are sealed before running the exam.
        for side in (0,1):
            a = plans[4+side][slot]
            ft.require(a == vote ^ side, 'changed reference')
            hits, _ = gg.apply(school, gg.roles(seed)[c.anchor], c, ACTIONS[a], True)
            actual[side] += hits
            rare[side] += hits*int(demand[i] == 1)
        for arm, plan in enumerate(plans):
            expected = (record[7] >> arm)&1
            ft.require(plan[slot] == (vote ^ (1-expected)), 'incorrect choice')
    return actual+rare


def summary(rows):
    results = {}
    for period in (0,1):
        for name in (*WORLDS,'paired'):
            group = [r for r in rows if ((r[0]-FIRST)%16)//8 == period
                     and (r[1] in ('visibility','truth') if name == 'paired' else r[1] == name)]
            totals, rare, switches = [0]*7, [0]*7, [0]*7
            errors = [[0,0] for _ in range(4)]
            paired = {}
            previous = {}
            for seed,world,_,_,_,_,_,mask,estimates,rewards in group:
                s, t = divmod(seed-FIRST,16)
                _, truth = settings(s,t,world)
                for j, rate in enumerate(estimates):
                    for k in (0,1):
                        errors[j][k] += (rate[k]-truth[k]*200000)**2
                diff = paired.setdefault(s, [0]*7)
                for j in range(7):
                    side = 1-((mask >> j)&1)
                    totals[j] += rewards[side]
                    rare[j] += rewards[side+2]
                    diff[j] += rewards[1-(mask&1)]-rewards[side]
                    key = s,world,j
                    switches[j] += int(previous.get(key,side) != side)
                    previous[key] = side
            wins = [[sum(d[j]>0 for d in paired.values()),sum(d[j]<0 for d in paired.values())]
                    for j in range(7)]
            results[name+str(period)] = dict(right=totals, rare=rare, changes=switches,
                                             squared=errors, wins=wins)
    end = results['paired1']
    ok = (end['right'][0] > end['right'][1] and end['wins'][1][0] > end['wins'][1][1]
          and all(results[w+'1']['squared'][0][1] < results[w+'1']['squared'][1][1]
                  for w in ('visibility','truth')))
    return results, ok, ok and end['right'][0] >= max(end['right'][2:4])


def run(series=SERIES):
    series = gg.validate(series,SERIES)
    head, copies = lab.gg2(), gg.hosts()
    before = [gg.fz.protected(h) for h in copies]
    rows, jobs, expected = [], [], []
    for s in series:
        for record,batch,check in prepare(copies,s,head):
            rows.append(record)
            jobs.extend(batch)
            expected.extend(check)
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed classroom')
    plans = lab.go.validate(lab.go.isolated(jobs), len(jobs))
    alone = lab.go.validate(lab.go.isolated(jobs[::7]), len(rows))
    ft.require(plans == expected and alone == expected[::7], 'changed restart')
    copies = gg.hosts()
    for j,row in enumerate(rows):
        row.append(score(copies,row,plans[7*j:7*j+7]))
    ft.require(before == [gg.fz.protected(h) for h in copies], 'changed FH answers')
    results, passed, general = summary(rows)
    return dict(schema='vw-gu-1',gg2=lab.go.gk.HEAD_ID,arms=ARMS,rows=rows,replay=pin(encode(plans)),
                isolated=pin(encode(alone)),summary=results,passed=passed,general=general)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: visibility11gu.py')
    print(encode(run()).decode())
