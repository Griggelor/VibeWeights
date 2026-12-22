"""Recompute independent budgets and verify discrete results across hosts."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('diagnosis', 'query', 'method', 'policy', 'selection', 'sharing')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11w.json'), parents)
    check(len({p['parent'] for p in parents}) == len({p['m'] for p in parents}) == 32, 'roots')
    check([p['trial'] for p in parents] == [*range(6521, 6537), *range(7521, 7537)], 'seeds')
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11w.json'), result, trial)
        runs.append(result['rows'])
    for parent, diag, query, method, policy, sel, sharing in zip(parents, *runs, strict=True):
        for r in (diag, query, method, policy, sel, sharing):
            proof = r['proof']
            check(proof['parent'] == parent['parent'] and r['seed'] == parent['trial'], 'ancestry')
            check(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'protection')
            for k in ('core', 'private'):
                match(proof[k], sharing['proof'][k])
            check(proof['restart'] and proof['withdrawal'], 'replay')
        check(len(sharing['lessons']) == 20 and
              sharing['lessons'] == query['lessons'] == policy['lessons'], 'course drift')
        check(diag['measurements'] == 72 and len(diag['sources']) == 12, 'source budget')
        conditions = [v['condition'] for v in diag['sources'].values()]
        check(len(set(conditions)) == 12 and 'misleading_accusation' in conditions, 'cases')
        for d in diag['sources'].values():
            for a in ('diagnosis', 'naive', 'search'):
                check(0 <= d[a]['correct'] <= 48 and
                      d[a]['localized'] == (d[a]['stage'] == d['expected']), 'diagnosis')
        for name, a in query['arms'].items():
            check(len(a['scores']) == 3 and query['exam_pairs'] == 64, 'query panels')
            for w in ('floor', 'mirror', 'reverse'):
                c = a['counts']
                check(c[w+'_requested'] == 32 and c[w+'_unanswered'] == 8 and
                      c[w+'_delivered'] == 24 and c[w+'_candidates'] == 256, 'query budget')
                check(all(0 <= s[w] <= 64 for s in a['scores']), 'query results')
                if name in ('periodic', 'timed'):
                    check(c.get(w+'_early', 0)+c.get(w+'_late', 0) == 16, 'timing')
        check(method['edge'] != method['control'] and method['steps'] == 512
              and method['base_cases'] == 2048, 'neural study')
        for name, worlds in method['scores'].items():
            for w in worlds.values():
                check(all(0 <= w[k] <= 64 for k in ('separate', 'positive', 'negative'))
                      and 0 <= w['ordinary'] <= 256, 'method scores')
        check(all(0 <= n <= 64 for n in method['transfer'].values()), 'transfer')
        schedule = policy['policy']['selected'][0]
        check(schedule.count('w') == schedule.count('d') == 5 and len(schedule) == 10 and
              set(policy['policy']['updates'].values()) == {320}, 'policy budget')
        check(policy['proof']['withdrawal_later_matches_fresh'], 'later replay')
        for a in policy['scores'].values():
            check(0 <= a['ordinary'] <= 1024 and 0 <= a['rare'] <= 512, 'policy scores')
        for world, data in sel['worlds'].items():
            for a in data['arms'].values():
                check(a['paid'] == 32 and all(0 <= a[f'hits_{k}'] <= 128 for k in (1, 2, 4))
                      and 0 <= a['confident_fail'] <= a['low_loss'] <= 8, 'selection budget')
        check(len(sharing['schedule']) == 40 and
              set(sharing['schedule'][-8:]) == {'classic', 'plus'}, 'retention gap')
        check(sharing['updates'] == 960 and sharing['student_updates'] == 400, 'long course')
        p, arms = sharing['packing'], sharing['arms']
        check(p['final_lost'] == 0 and len(p['owners']) == 41 and p['index_bytes'] == 820,
              'routing checks')
        check(all(len(row) == 5 and all(0 <= v <= i for v in row)
                  for i, row in enumerate(p['owners'])), 'forward dependency')
        copies = [len(set(col)) for col in zip(*p['owners'])]
        # 32x32+bias, 7x32+bias, 7x7, 32x2+bias, auxiliary projection + gates.
        sizes = (1056, 256, 49, 66, 72)
        check(copies == p['copies'] and p['parameter_bytes'] ==
              8*sum(a*b for a, b in zip(copies, sizes)), 'group sizes')
        unit = arms['last']['weight_bytes']
        check(unit == 8*sum(sizes) and arms['full']['weight_bytes'] == 41*unit and
              arms['random']['weight_bytes'] == unit*(p['parameter_bytes']//unit)
              and arms['shared']['weight_bytes'] == p['parameter_bytes'], 'storage')
        for arm in arms.values():
            for k, s in arm['scores'].items():
                base = arms['full']['scores'][k]
                check(0 <= s['hits'] <= s['n'] == base['n'] and
                      base['hits']-s['lost']+s['gained'] == s['hits'], 'retention')
    print('PT11W matched six trials, 32 lines, budgets, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
