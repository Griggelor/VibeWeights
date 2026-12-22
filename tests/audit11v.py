"""Cross-host verification and independent checks of budgets, lineage and gates."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('relations', 'synthesis', 'source', 'questions', 'dream', 'repair')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11v.json'), parents)
    check(len({p['parent'] for p in parents}) == len({p['m'] for p in parents}) == 32, 'roots')
    check([p['trial'] for p in parents] == [*range(5521, 5537), *range(6521, 6537)], 'seeds')
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11v.json'), result, trial)
        runs.append(result['rows'])
    for parent, free, synth, source, questions, dream, repair in zip(parents, *runs, strict=True):
        for r in (free, synth, source, questions, dream, repair):
            proof = r['proof']
            check(proof['parent'] == parent['parent'] and r['seed'] == parent['trial'], 'ancestry')
            check(proof['core_checked'] == 1024 and proof['private_checked'] == 256, 'protection')
            for k in ('core', 'private'):
                match(proof[k], dream['proof'][k])
            check(proof['restart'] and proof['withdrawal'], 'replay')
        check(len(dream['lessons']) == 20 and
              dream['lessons'] == questions['lessons'] == source['lessons'], 'course drift')
        check(free['observations']['train'] == 80 and free['observations']['probe'] == 40
              and free['proof']['deletion'], 'observations')
        check(synth['shared']['checked'] == 185 and 0 < synth['active'] <= 80, 'feature search')
        for arm in synth['arms'].values():
            for w in ('floor', 'mirror'):
                values = arm[w+'_pairs']
                check(len(values) == 3 and all(0 <= n <= 32 for n in values), 'synthesis')
        match(repair['before'], synth['shared']['validation'])
        check(repair['paid'] == (120 if repair['before'] > 1.e-6 else 0), 'repair cost')
        if repair['patch'] is None:
            match(repair['scores']['original'], repair['scores']['revised'])
        else:
            check(repair['after'] < repair['before'] and repair['paid'] == 120, 'repair admission')
        arms = source['arms']
        check(arms['random']['queries'] == arms['learned']['queries'] <= 128, 'queries')
        check(arms['never']['queries'] == 0 and arms['all']['queries'] == 1024, 'references')
        for a in arms.values():
            check(a['decisions'] == 1024 and a['transitions'] == 120, 'stream')
            match(a['net'], round(a['hits']-.04*a['queries'], 2))
        for h in source['causal']['horizons'].values():
            check(h['checks'] == len(source['causal']['selected']) <= 8, 'causal checks')
        for w in questions['worlds'].values():
            for a in w['arms'].values():
                counts = a['counts']
                check(counts['prepare_paid'] == counts['target_paid'] == 128, 'budget')
                check(counts['target_replicated_flip'] <= counts['target_endpoint_flip'] <= 32,
                      'replication')
                match(a['strategy'], w['arms']['learned']['strategy'])
                check(a['scores']['wording'] == a['scores']['separate'], 'question parser')
        c, gate = dream['course'], dream['gate']
        check(c['confirmations'] == 24*304 and c['expert_updates'] == 576, 'long course')
        check(len(c['schedule']) == 24 and c['schedule'][-4:] == ['classic', 'plus']*2,
              'retention gap')
        for name, updates in c['updates'].items():
            check(updates == (120 if name == 'wake' else 240), 'updates')
        check(c['active_bytes']*25 == len(c['active'])*c['archive_bytes'], 'weights')
        for j, (p, k) in enumerate(zip(c['parents'], c['near'], strict=True)):
            check(p in c['active'] and p < j and 0 <= k < max(j, 1), 'invalid branch')
        check(gate['reversible'] and gate['accepted'] == (gate['lost'] == 0)
              and dream['choice'] == ('dream' if not gate['lost'] else 'active'), 'unsafe fusion')
        for arm in dream['scores'].values():
            for panels in arm.values():
                check(all(0 <= n <= 32 for n in panels.values()), 'score')
                if 'wording' in panels:
                    check(panels['wording'] == panels['separate'], 'parser')
    print('PT11V matched six trials, 32 lines, budgets, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
