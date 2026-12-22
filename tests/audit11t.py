"""Cross-host checks and independent budget/ancestry invariants."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('questions', 'path', 'source', 'reentry')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11t.json'), parents)
    check(len({p['parent'] for p in parents}) == len({p['m'] for p in parents}) == 32, 'roots')
    check([p['trial'] for p in parents] == [*range(3521, 3537), *range(4521, 4537)], 'seeds')
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11t.json'), result, trial)
        runs.append(result['rows'])
    for parent, q, path, source, reentry in zip(parents, *runs, strict=True):
        for r in (q, path, source, reentry):
            proof = r['proof']
            check(proof['parent'] == parent['parent'] and r['seed'] == parent['trial'], 'ancestry')
            check(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'protection')
            for k in ('core', 'private'):
                match(proof[k], q['proof'][k])
            check(len(r['lessons']) == 20 and r['lessons'] == q['lessons'], 'course drift')
        for r in (path, source):
            check(r['proof']['restart'] and r['proof']['withdrawal'], 'replay')
        for w in ('floor', 'mirror'):
            cases = q['worlds'][w]
            for name, a in cases['arms'].items():
                c = a['counts']
                check(c['paid'] == 416 and c['attempts'] >= c['inspected'] == 784, 'questions')
                check(c['shared'] <= c['unanimous'] <= 416, 'common errors')
                check(c['distinguishing'] <= c['flips'] <= 208, 'pairs')
                check(c['extra_seats']+c['program_seats'] <= 60, 'committee')
                if name == 'fixed':
                    check(c['expanded'] == c['extra_seats'] == 0, 'expanded fixed pool')
                if name == 'neural':
                    check(c['program_seats'] == 0, 'unlicensed program')
            for k, v in cases['tracks']['latest']['end'].items():
                match(v, cases['arms']['diverse'][k])
            for name in ('frozen', 'archive'):
                match(cases['tracks'][name]['later'], cases['tracks'][name]['end'])
            retry = reentry['worlds'][w]
            check(retry['first'] == cases['first'] and
                  retry['receipt'] == cases['arms']['diverse']['receipt'], 'changed transcript')
            for arms in retry['arms'].values():
                for j, k in enumerate(('separate', 'old_context')):
                    picks = [arms[m]['picks'][j] for m in ('without', 'with')]
                    check(picks[0] < 21 and picks[1] in (picks[0], 21), 'archive access')
                    if picks[1] != 21:
                        match(arms['with'][k], arms['without'][k])
        for name, a in path['arms'].items():
            check(a['paid'] == 384 and a['feedback'] == 768 and len(a['actions']) == 12, 'path')
            check(a['branches'] == 72 and a['slots'] == 8448 and a['updates'] == 264, 'work')
            check(a['width'] == 32+4*a['actions'].count('grow'), 'width')
            check(name == 'adaptive' or name[3:] not in a['actions'], 'control leak')
        for a in source['arms'].values():
            check(a['audits'] == 800 and a['audit_windows'] == 32 and a['transitions'] == 120,
                  'audit windows')
            match(a['net'], a['hits']-.04*(a['queries']+a['audits']))
            check(a['wrong'] == a['missed']+a['queries']-a['unnecessary'], 'missing answer')
    print('PT11T matched four experiments, 32 lines, budgets and recovery checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
