"""Recompute both learned witness tables, all bindings, transitions and answer decisions."""
from collections import Counter
import json
from pathlib import Path
import runpy

gf = runpy.run_path(str(Path(__file__).with_name('verify_gf.py')))
digest, wire = gf['digest'], gf['wire']
PIN = 'e9767c655587e882ff2dcd52ec999ed500cfc9c2164f6a39147a97892b3be25e'


def require(condition):
    if not condition:
        raise ValueError('inconsistent GI evidence')


def tip(value):
    return digest(wire(value))


def fit(rows):
    hits = Counter()
    for c, _, _, y, _ in rows:
        for i, v in enumerate(c[0]):
            if v:
                hits[i, 2*y+(v > 0)] += 1
    yes = sum(r[-2] for r in rows)
    return [[len(rows)-yes, yes], [[name, [hits[i, j] for j in range(4)]]
                                    for i, name in enumerate(('first', 'second'))]]


def review(record, policies):
    bases = record['bases']
    require(len(bases) == 2 and bases[0]['case'][:2] != bases[1]['case'][:2])
    root = current = tip(['gi-1', list(map(tip, bases)), policies])
    scopes = json.loads(wire(bases))
    active = ['first', 'first']
    rev = [0, 0]
    used = set()
    index = refused = 0

    def stamp(i):
        return tip([root, i, active[i], rev[i], tip(scopes[i]), index, policies[index]])

    def valid(event):
        kind, i, binding, clock, source, tag, vote = event
        if tag in used:
            return False
        if kind == 'learn':
            return (i, binding, clock, source, vote) == (-1, current, index+1, 'host', None)
        if i not in (0, 1) or binding != stamp(i):
            return False
        log = scopes[i]['events']
        if clock <= (log[-1][2] if log else scopes[i]['closed']):
            return False
        if kind == 'report':
            return source == active[i] and type(vote) is bool
        if kind == 'revoke':
            return source == active[i] and vote is None
        return kind == 'transfer' and source != active[i] and source in ('first', 'second') and vote is None

    def decision(i):
        log = scopes[i]['events']
        if not log:
            return [None, 'awaiting-witness']
        prior, by_source = policies[index]
        row = dict(by_source)[active[i]]
        vote = int(log[-1][3])
        good = (1+prior[1])*(1+row[2+vote])*(2+sum(row[:2]))
        bad = (1+prior[0])*(1+row[vote])*(2+sum(row[2:]))
        return [None, 'new-evidence'] if good < 4*bad else [record['original'][i], 'alias']

    require(len(record['events']) == 9 and len(record['samples']) == 10)
    for count, sample in enumerate(record['samples']):
        require(sample == [count, index, current, [decision(0), decision(1)]])
        for at, rejected in record['rejected']:
            if at == count:
                require(not valid(rejected))
                refused += 1
        if count == 9:
            break
        event = record['events'][count]
        require(valid(event))
        kind, i, _, clock, source, tag, vote = event
        used.add(tag)
        current = tip([current, event])
        if kind == 'learn':
            index += 1
        elif kind == 'report':
            scopes[i]['events'].append([source, tag, clock, vote, None])
        else:
            active[i] = source if kind == 'transfer' else None
            rev[i] += 1
            scopes[i].update(events=[], closed=clock)
    require(refused == 7 and index == 1 and rev == [3, 0])
    require(record['sessions'] == [6, 6, 7, 9] and record['interrupted'] == 6)


def verify():
    raw = Path(__file__).with_name('journal11gi.json').read_bytes()
    source = Path(__file__).with_name('advice11gf.json').read_bytes()
    report = json.loads(raw)
    require(report['source'] == digest(source) == gf['PIN'])
    training = json.loads(source)['training']
    policies = [fit(training[:32]), fit(training)]
    require(report['policy'] == policies)
    require([r['seed'] for r in report['series']] == [1100, 1101])
    for record in report['series']:
        review(record, policies)
    require(digest(raw) == PIN and raw == wire(report)+b'\n')
    print('GI agreement on 2 calibrations, 18 transitions, 14 rejections and 40 answers')


if __name__ == '__main__':
    verify()
