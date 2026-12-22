"""Recalculate the reported totals with the standard library from this directory."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).parent
ARMS = ('start', 'repeat', 'broad')


def read(prefix):
    lines = [r for i in range(8) for r in json.loads((ROOT/f'{prefix}{i}.json').read_text())]
    assert len({r['seed'] for r in lines}) == len(lines) == 32
    return lines


def totals(entries, mode):
    rows = [t[mode] for t in entries]
    known = [r for r in rows if r['choice'] < 0]
    flagged = [r for r in rows if r['errors'] >= 5]
    result = dict(stages=list(map(sum, zip(*(r['hits'] for r in rows)))),
                  ceiling=sum(r['ceiling'] for r in rows),
                  success=sum(r['hits'][-1] >= 103 for r in rows),
                  routes=Counter(r['route'] for r in rows),
                  provisional=Counter(r['provisional'] for r in rows),
                  keep=len(known), carry=sum(r['carry'] for r in rows),
                  loss=sum(r['lost'] for r in rows), gain=sum(r['gained'] for r in rows),
                  better=sum(r['hits'][-1] > r['hits'][1] for r in rows),
                  worse=sum(r['hits'][-1] < r['hits'][1] for r in rows),
                  flags=len(flagged), flagged_old=sum(r['hits'][1] for r in flagged),
                  flagged_final=sum(r['hits'][-1] for r in flagged),
                  widths=[min(t['n'] for t in entries), max(t['n'] for t in entries)],
                  offers=[min(t['offers'] for t in entries), max(t['offers'] for t in entries)])
    if 'pause' in rows[0]:
        p = [r['pause'] for r in rows]
        result.update(direct=sum(e['direct'] for e in p), admitted=sum(e['admitted'] for e in p),
                      immediate=sum(e['immediate'][1] for e in p), later=sum(e['later'][1] for e in p),
                      selected=[sum(e['admitted'] and e[key][0] == t['n'] for t, e in zip(entries, p))
                                for key in ('immediate', 'later')])
    return result


def audit(entries):
    return {k:{name:sum(e[k][name] for e in entries) for name in ('n', 'b', 'a', 'loss', 'gain')}
            for k in entries[0]}


def comparison(lines, arm):
    metrics = dict(final=lambda r:r['hits'][-1], ceiling=lambda r:r['ceiling'])
    if 'pause' in lines[0]['arms'][arm][0]['wide']:
        metrics.update(direct=lambda r:r['pause']['direct'],
                       immediate=lambda r:r['pause']['immediate'][1],
                       later=lambda r:r['pause']['later'][1])
    result = {}
    tasks = [t for line in lines for t in line['arms'][arm]]
    for key, metric in metrics.items():
        delta = [metric(t['wide'])-metric(t['active']) for t in tasks]
        groups = [sum(delta[j:j+8]) for j in range(0, 256, 8)]
        result[key] = [dict(delta=sum(g), wins=sum(v > 0 for v in g), ties=g.count(0))
                       for g in (groups[:16], groups[16:], delta)]
    result['new'] = sum(t['wide']['choice'] >= len(t['active']['pool']) for t in tasks)
    return result


def calculate():
    result = dict(diag={}, confirm={})
    old, new = read('diag'), read('confirm')
    for arm in ARMS:
        tasks = [t for line in old for t in line['arms'][arm]]
        modes = ('active', 'fixed96', 'fixed', 'wide')
        result['diag'][arm] = dict(
            overall={m:totals(tasks, m) for m in modes},
            comparison=comparison(old, arm), audit=audit([t['audit'] for t in tasks]),
            tasks={k:{m:totals(tasks[j::8], m) for m in ('active', 'wide')}
                   for j,k in enumerate(range(52, 60))})
    result['overlap'] = {}
    for arm in ARMS[:2]:
        pairs = [(a['active'], b['active']) for line in old
                 for a, b in zip(line['arms'][arm], line['arms']['broad'])]
        result['overlap'][arm] = {k:sum(len(set(a[k]) & set(b[k])) for a,b in pairs)
                                  for k in ('queries', 'train')}
    tasks = [t for line in new for t in line['arms']['broad']]
    for mode in ('active', 'wide'):
        result['confirm'][mode] = dict(
            overall=totals(tasks, mode), audit=audit([t[mode]['audit'] for t in tasks]),
            tasks={k:totals(tasks[j::8], mode) for j,k in enumerate(range(60, 68))},
            groups=[totals([t for t in tasks if (t['task']-60)//4 == i], mode) for i in range(2)])
    result['confirm']['comparison'] = comparison(new, 'broad')
    return result


if __name__ == '__main__':
    print(json.dumps(calculate(), sort_keys=True, separators=(',', ':')))
