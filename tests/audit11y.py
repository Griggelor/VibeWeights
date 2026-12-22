"""Replication contract. Numerical evidence plus independently checked invariants."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('gap', 'collision', 'scope', 'dream', 'course', 'ablation')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_course(row):
    order = row['schedule']
    check(len(order) == 48 and order[:4] == order[-4:] == ['floor', 'mirror']*2 and
          not set(order[:4]).intersection(order[4:-4]), 'delayed return')
    reference = row['arms']['adaptive']['events']
    check(0 <= row['proof']['removed'] < 48 and row['proof']['changed_weights'], 'withdrawal')
    for name, a in row['arms'].items():
        check(len(a['events']) == 48 and len(a['replay']) == 48 and 0 <= a['taught'] <= 576,
              'course incomplete')
        check(set(a['return_exams']) == {'3', '43', '47'} and all(
            len(pair) == 2 and all(0 <= v <= 64 for v in pair) for pair in a['return_exams'].values()),
            'return exams')
        cursor, paths = 0, 2
        for j, event in enumerate(a['events']):
            old, new, action, tried, drills, hits, transfer, conflict, alarm, paid = event
            check(0 <= old < paths and action in range(6), 'nonexistent route')
            check(all(v in (0, 1) for v in (conflict, alarm, paid)) and
                  paid == reference[j][-1] == reference[j][-2], 'unequal payment plan')
            check(tried in ((1, 5) if paid else (0,)), 'proposal budget')
            if name in ('expert', 'output', 'combine', 'all'):
                check(tried == paid*(5 if name == 'all' else 1), 'control budget')
                if name != 'all':
                    check(action in (0, {'expert': 5, 'output': 1, 'combine': 2}[name]), 'control type')
            elif action > 1:
                check(tried == 5, 'skipped escalation')
            if action:
                check(paid and new == paths, 'unpaid growth')
                paths += 1
            check(0 <= new < paths and 0 <= hits <= 64 and 0 <= transfer <= 64, 'application')
            check(0 <= drills <= 4 and all(0 <= k <= j for k in a['replay'][cursor:cursor+drills]),
                  'future drill')
            if name in ('early', 'late', 'cyclic'):
                check(drills == 4*int({'early': j < 12, 'late': j >= 36,
                                       'cyclic': j%4 == 3}[name]), 'clock')
            cursor += drills
        check(paths == a['paths']+2 and cursor == 48, 'archive or replay')


def verify_dream(row):
    proof, arms = row['proof'], row['arms']
    check(proof['originals_preserved'] and proof['cold_recovery'] and
          len(row['challenge']) == 8 and all(c[m]['labels'] == 16 for c in row['challenge']
                                              for m in ('active', 'random')), 'challenge count')
    check(arms['full']['weight_bytes'] == row['cold_archive_bytes'], 'cold archive')
    unit = row['cold_archive_bytes']//9
    check(0 <= arms['active']['weight_bytes']-arms['active_random_subset']['weight_bytes'] < unit,
          'active budget')
    for a in arms.values():
        for s in a['scores'].values():
            check(s['n'] == 32 and s['hits'] == int(s['mask'], 16).bit_count() and
                  len(s['mask']) == 8, 'pair counts')
    for m in ('active', 'random'):
        check(arms[m]['sharing']['final_lost'] == 0, 'internal loss')
        for panel, r in row['attribution'][m].items():
            old, new = arms['full']['scores'][panel], arms[m]['scores'][panel]
            check((r['old_route'], r['original']) == (old['route'], old['hits']) and
                  (r['new_route'], r['routed']) == (new['route'], new['hits']), 'wrong routing')
            for k, a, b in [('weights', 'original', 'at_original_route'),
                            ('routing', 'at_original_route', 'routed')]:
                check(r[b]-r[a] == r[k]['gained']-r[k]['lost'], 'bad attribution')


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11y.json'), parents)
    check([r['trial'] for r in parents] == [*range(8521, 8537), *range(9521, 9537)]
          and len({r['parent'] for r in parents}) == 32, 'origins')
    groups = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11y.json'), result, trial)
        groups.append(result['rows'])
        for pair in result['comparisons'].values():
            check(len(pair) == 2 and all(r['wins']+r['ties'] <= 16 and
                r['passed'] == (r['wins'] >= 9 and r['delta'] > 0) for r in pair), 'paired rule')
    for parent, q, c, s, d, t, z in zip(parents, *groups, strict=True):
        for row in (q, c, s, d, t, z):
            p = row['proof']
            check(p['parent'] == parent['parent'] and row['seed'] == parent['trial'] and
                  p['core_checked'] == 1024 and p['private_checked'] == 256 and
                  p['core'] == q['proof']['core'] and p['private'] == q['proof']['private'] and
                  p['restart'] and p['withdrawal'], 'protection')
        for env, modes in q['scores'].items():
            for worlds in modes.values():
                for v in worlds.values():
                    check(v['episodes'] == 8 and v['requests'] == 96 and v['answers'] ==
                          (96 if env == 'clean' else 88) and 0 <= v['hits'] <= v['forced'] <= 512 and
                          v['pool_shared_wrong'] == v['shared_wrong']+v['missed_shared_wrong'], 'inquiry')
        for v in c['questions'].values():
            check(0 <= v['near'] <= 16 and all(0 <= k <= v['near'] for k in v['confirmed'].values()),
                  'unconfirmed pair')
        for w in c['worlds'].values():
            for a in w['scores'].values():
                check(0 <= a['changed'] <= w['flips'] <= 128 and 0 <= a['ordinary'] <= 128 and
                      a['changed'] <= a['pairs'] == int(a['mask'], 16).bit_count(), 'collision')
        for h in s['hypotheses'].values():
            check(0 <= h['contradictions'] <= 64 and h['accepted'] == (h['contradictions'] == 0),
                  'scope of retraction')
        for modes in s['scores'].values():
            for a in modes.values():
                check(all(0 <= v['rows'] <= v['total'] == 192 for v in a.values()), 'scope test')
        verify_dream(d)
        verify_course(t)
        ref = t['arms']['adaptive']
        for name, a in z['arms'].items():
            check(0 <= a['anchor'] <= 512 and 0 <= a['anchor_transfer'] <= 512 and
                  a['proposals'] == a['purchases']+4*a['escalations'], 'intervention')
            if name != 'own':
                check(a['purchases'] == sum(e[9] for e in ref['events']), 'unmatched controls')
            if name == 'reference':
                check(a['receipt'] == ref['receipt'] and a['hits'] == sum(e[5] for e in ref['events'])
                      and a['transfer'] == sum(e[6] for e in ref['events']), 'replication')
    print('PT11Y matched six trials, 32 lines, budgets, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
