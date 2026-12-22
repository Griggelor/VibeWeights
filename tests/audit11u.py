"""Cross-host verification and checks independent of experiment scoring."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('memory', 'neural', 'simplify', 'source', 'context')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11u.json'), parents)
    check(len({p['parent'] for p in parents}) == len({p['m'] for p in parents}) == 32, 'roots')
    check([p['trial'] for p in parents] == [*range(4521, 4537), *range(5521, 5537)], 'seeds')
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11u.json'), result, trial)
        runs.append(result['rows'])
    for parent, memory, neural, simplify, source, context in zip(parents, *runs, strict=True):
        for r in (memory, neural, simplify, source, context):
            proof = r['proof']
            check(proof['parent'] == parent['parent'] and r['seed'] == parent['trial'], 'ancestry')
            check(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'protection')
            for k in ('core', 'private'):
                match(proof[k], memory['proof'][k])
            check(len(r['lessons']) == 20 and r['lessons'] == memory['lessons'], 'course drift')
            check(proof['restart'] and proof['withdrawal'], 'replay')
        match(memory['receipts'], neural['receipts'])
        check(context['receipts'][0] == memory['receipts'][0] and
              context['receipts'][1] != memory['receipts'][1], 'transfer stream')
        match(neural['arms']['archive'], memory['arms']['adaptive'])
        for r in (memory, neural, context):
            for a in r['arms'].values():
                check(0 <= a['hits'] <= 1152, 'stream score')
                for k in ('floor', 'mirror', 'classic', 'plus'):
                    check(0 <= a[k] <= 96, 'panel score')
                for age in (0, 8, 32, 64):
                    check(0 <= a[f'after_{age}'] <= 88, 'transition')
        for mode, a in memory['arms'].items():
            check(a['confirmations'] == (0 if mode == 'unpaid' else 1152), 'stream budget')
            check(a['archive_bytes'] == a['parameter_bytes']*a['stored'], 'memory accounting')
            check(a['reads'] <= a['stored'] <= a['writes'] <= 160, 'storage')
            check(a['updates'] == (288 if mode == 'repeat' else 0), 'relearning')
        arms = memory['arms']
        check(arms['all']['stored'] == 160 and arms['random']['stored'] == arms['fixed']['stored']
              == 8 and arms['small']['stored'] <= 4 and arms['adaptive']['stored'] <= 8,
              'wrong storage limit')
        check(arms['restricted']['reads'] <= 2 and arms['search2']['search'] <= 17856, 'access')
        check(arms['current']['hits'] == arms['unpaid']['hits'], 'unused feedback')
        check(context['updates'] == 640, 'encoder effort')
        for mode in ('own', 'narrow', 'recent', 'labels', 'blind'):
            check(neural['arms'][mode]['updates'] == 640, 'unequal practice')
        for w in simplify['worlds'].values():
            for mode, a in w['arms'].items():
                c = a['counts']
                check(c['target_paid'] == c['prepare_paid'] == 192, 'answer budget')
                check(c['target_isolated_trials'] == (0 if mode == 'external' else 64), 'isolation')
                check(c['target_isolated_given_flip'] <= c['target_endpoint_flip'], 'flip')
                match(a['selector'], w['arms']['learned']['selector'])
                check(a['scores']['wording'] == a['scores']['separate'], 'reading drift')
        for name, a in source['arms'].items():
            check(a['decisions'] == 1024 and a['transitions'] == 120, 'source stream')
            check(a['audits'] == 25*a['completed_windows'] == 25*a['audit_windows'], 'costs')
            if name in ('never', 'disagree', 'uncertainty'):
                check(a['audits'] == 0, 'paid control')
            match(a['net'], round(a['hits']-.04*(a['queries']+a['audits']), 2))
            check(a['wrong'] == a['missed']+a['queries']-a['unnecessary'], 'missing answer')
    print('PT11U matched five trials, 32 lines, budgets and recovery checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
