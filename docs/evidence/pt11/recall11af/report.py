"""Reproduce the published aggregates and gates using the standard library only."""
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).parent
METHODS = ('base', 'latest', 'checks', 'full')
STRATEGIES = ('fixed', 'random', 'active')


def read(group):
    rows = [r for i in range(8) for r in json.loads((ROOT/f'{group}{i}.json').read_text())]
    start = 14521 if group == 'diag' else 16521
    assert [r['seed'] for r in rows] == [start+1000*g+k for g in range(2) for k in range(16)]
    return rows


def diagnose(rows, mode):
    tasks = [t[mode] for r in rows for t in r['tasks']]
    added = [t for t in tasks if t['admitted']]
    out = dict(admitted=len(added), direct=sum(t['direct'] for t in tasks),
               evidence_first=[sum(t['evidence_ranks'][i] == 1 for t in added) for i in range(3)],
               gap_added=sum(t['direct']-t['end']['hits'] for t in added),
               gap_other=sum(t['direct']-t['end']['hits'] for t in tasks if not t['admitted']))
    for k in ('now', 'end'):
        ranks = [t[k]['rank'] for t in added]
        out[k] = dict(median=median(ranks), first=ranks.count(1), top5=sum(v <= 5 for v in ranks),
                      equal=sum(t[k]['older_equal'] > 0 for t in added),
                      better=sum(t[k]['older_better'] > 0 for t in added),
                      **{v:sum(t[k][v] for t in tasks) for v in ('hits', 'no_place', 'no_verb', 'same_old')})
    return out


def paired(rows, delta):
    results = []
    for group in (rows[:16], rows[16:]):
        ds = [sum(delta(t) for t in c['tasks']) for c in group]
        wins = sum(d > 0 for d in ds)
        results.append(dict(delta=sum(ds), wins=wins, ties=ds.count(0),
                            passed=len(group) == 16 and wins >= 9 and sum(ds) > 0))
    return results


def scores(rows):
    return {m:sum(t['hits'][m] for t in rows) for m in METHODS}


def queries(items):
    result = {}
    for mode in STRATEGIES:
        entries = [item[mode] for item in items]
        result[mode] = dict(hits=sum(r[1] for r in entries), paid=sum(len(r[3]) for r in entries),
                            flagged=sum(r[2] for r in entries),
                            withheld_correct=sum(r[1] for r in entries if r[2]),
                            withheld_wrong=sum(128-r[1] for r in entries if r[2]))
    return result


def stage(rows):
    tasks = [t for r in rows for t in r['tasks']]
    turn = rows[0]['turn']
    assert all(r['turn'] == turn for r in rows)
    out = dict(hits=scores(tasks), width=sum(r['width'] for r in rows),
               admitted=sum(t['added'] for t in tasks),
               same_latest=sum(t['selected']['full'] == t['selected']['latest'] for t in tasks),
               families=[scores([t for t in tasks if (t['task']-68)//4 == i]) for i in range(2)],
               loss=sum(t['against_base'][0] for t in tasks), gain=sum(t['against_base'][1] for t in tasks),
               no_place=list(map(sum, zip(*(t['place'] for t in tasks)))),
               no_verb=list(map(sum, zip(*(t['verb'] for t in tasks)))),
               groups={}, by_task={k:scores([t for t in tasks if t['task']==k]) for k in range(68, 76)})
    for g in rows[0]['groups']:
        group = [r['groups'][g] for r in rows]
        out['groups'][g] = dict(hits=scores(group), **{
            m:list(map(sum,zip(*(r[m] for r in group)))) for m in ('against_base', 'since_start')})
    if 'noise' not in rows[0]:
        return out
    out['compare'] = {m:paired(rows, lambda t:t['hits']['full']-t['hits'][m]) for m in METHODS[:-1]}
    out['primary'] = (all(g['passed'] for g in out['compare']['base']) and
                      all(f['full'] > f['base'] for f in out['families']))
    a, b = out['groups']['familiar']['against_base']
    n = len(rows)*12*128
    out['protected'] = 100*a <= 3*n and 100*(a-b) <= n
    out['noise'] = queries([r['noise'] for r in rows])
    for key in ('ask', 'clear'):
        out[key] = queries([t[key] for t in tasks])
        out[key]['compare'] = {m:paired(rows, lambda t:t[key]['active'][1]-t[key][m][1])
                               for m in STRATEGIES[:-1]}
        out[key]['passed'] = all(g['passed'] for pair in out[key]['compare'].values() for g in pair)
    return out


def calculate():
    prior, course = read('diag'), read('course')
    assert all(len(r['curve']) == 11 for r in course)
    return dict(diagnosis={m:diagnose(prior, m) for m in ('active', 'wide')},
                stages={group[0]['turn']:stage(group) for group in zip(*(r['curve'] for r in course))},
                protection={j:{g:sum(r['safety'][j][g]['n'] for r in course)
                               for g in ('rare', 'dependent')} for j in ('96', '1632')},
                bridge={m:sum(r['curve'][-1]['bridge'][m] for r in course)
                        for m in ('still', 'video', 'reversed')},
                answers=sum(r['answers'] for r in course),
                bytes=sum(r['private_bytes'] for r in course))


if __name__ == '__main__':
    print(json.dumps(calculate(), sort_keys=True, separators=(',', ':')))
