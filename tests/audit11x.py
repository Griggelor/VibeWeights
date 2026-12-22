"""Cross-host verification of lineage, numerical results and experimental budgets."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('gap', 'growth', 'invariance', 'retention', 'time', 'control')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_growth(r):
    schedule = r['schedule']
    check(len(schedule) == 24 and len(set(schedule)) == 6 and
          all(set(schedule[i:i+6]) == set(schedule) for i in range(0, 24, 6)), 'order')
    for name, a in r['arms'].items():
        paths = 2
        check(len(a['events']) == 24, 'incomplete course')
        for j, e in enumerate(a['events']):
            check(e['j'] == j and 0 <= e['initial'] < paths, 'unavailable channel')
            paid = (name in ('fixed', 'always') or (name != 'static' and e['gap']))
            check(e['paid'] == 12+192*paid, 'confirmation cost')
            check(e['proposals'] == paid*(1 if name == 'fixed' else 4), 'search cost')
            if e['action'] != 'reuse':
                check(paid and e['chosen'] == paths, 'invalid expansion')
                paths += 1
            check(0 <= e['chosen'] < paths and 0 <= e['hits'] <= 64
                  and 0 <= e['prior'] <= 64, 'application')
        check(paths == a['extra']+2 and set(a['exam']) == set(schedule), 'archive size')
        for v in a['exam'].values():
            check(v['hits'] == int(v['mask'], 16).bit_count() and
                  len(v['mask']) == 8 and 0 <= v['index'] < paths, 'final exam')
    check(r['arms']['fixed']['extra'] == 24 and r['arms']['static']['extra'] == 0,
          'growth references')


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11x.json'), parents)
    check(len({p['parent'] for p in parents}) == len({p['m'] for p in parents}) == 32, 'roots')
    check([p['trial'] for p in parents] == [*range(7521, 7537), *range(8521, 8537)], 'seeds')
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11x.json'), result, trial)
        runs.append(result['rows'])
    for parent, gap, growth, inv, keep, time, control in zip(parents, *runs, strict=True):
        for r in (gap, growth, inv, keep, time, control):
            proof = r['proof']
            check(proof['parent'] == parent['parent'] and r['seed'] == parent['trial'], 'ancestry')
            check(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'protection')
            for k in ('core', 'private'):
                match(proof[k], gap['proof'][k])
            check(proof['restart'] and proof['withdrawal'], 'replay')
        check(len(keep['lessons']) == 20 and keep['lessons'] == time['lessons'], 'PT11R drift')
        for env, modes in gap['scores'].items():
            for worlds in modes.values():
                check(len(worlds) == 6, 'missing law')
                for d in worlds.values():
                    check(d['requests'] == 96 and d['answers'] == (96 if env == 'clean' else 88)
                          and d['episodes'] == 8, 'inquiry cost')
                    check(0 <= d['hits'] <= d['forced'] <= 512 and
                          d['hits'] <= 64*(8-d['withheld']), 'abstention')
        verify_growth(growth)
        ref = growth['arms']['distance']['events']
        check([e['paid'] > 12 for e in ref] == control['plan'] and
              sum(e['paid'] for e in ref) == control['paid'] and
              sum(e['hits'] for e in ref) == control['reference'], 'matched costs')
        for arm in control['arms'].values():
            check(arm['extra'] == sum(control['plan']) and 0 <= arm['hits'] <= 1536,
                  'fixed expansion')
            check(all(0 <= j < 2+sum(control['plan'][:i+1])
                      for i, j in enumerate(arm['choices'])), 'future path')
        for w, tests in inv['hypotheses'].items():
            for mode, trial in tests.items():
                check(trial['accepted'] == (trial['mismatches'] == 0)
                      and 0 <= trial['mismatches'] <= 32, 'counterexamples')
                if not trial['accepted']:
                    match(inv['scores'][w][mode], inv['scores'][w]['raw'])
            for a in inv['scores'][w].values():
                for v in a.values():
                    check(0 <= v['rows'] <= v['total'] and
                          2*v.get('pairs', 0) <= v['rows'], 'invariance exam')
        arms = keep['arms']
        check(arms['full']['weight_bytes'] == keep['cold_archive_bytes'] and
              arms['random']['weight_bytes'] == arms['recovery']['weight_bytes']
              <= arms['shared']['weight_bytes'], 'retention budget')
        check(len(keep['events']) == 8 and keep['sharing']['final_lost'] == 0, 'retention')
        for event in keep['events']:
            a, b = event['before'], event['after']
            for i, (old, new) in enumerate(zip(a['routes'], b['routes'], strict=True)):
                prior = int(a['masks'][i][old], 16)
                candidate = int(b['masks'][i][new], 16)
                check((prior & ~candidate) == 0, 'internal loss')
        for a in arms.values():
            for s in a['scores'].values():
                check(s['route'] in a['ids'] and s['hits'] == sum(s['successes'])
                      and len(s['successes']) == s['n'] == 32, 'routing')
        check(time['course']['schedule'][8:56].count('classic') == 0, 'retention gap')
        for name, a in time['arms'].items():
            check(a['selection_probes'] == len(a['allocations']) == sum(a['allocations']) ==
                  len(a['replay']) == 64 and a['updates'] == 128, 'time budget')
            cursor = 0
            for i, n in enumerate(a['allocations']):
                check(0 <= n <= 4 and all(0 <= j <= i for j in a['replay'][cursor:cursor+n]),
                      'future exposure')
                cursor += n
            check(0 <= a['delayed_return'] <= 32 and 0 <= a['taught_facts_final'] <= 128,
                  'return test')
    print('PT11X matched six trials, 32 lines, budgets, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
