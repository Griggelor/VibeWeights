"""Cross-host checks for PT11Z evidence, boundaries and comparable costs."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('rare', 'novel', 'share', 'route', 'product', 'veto', 'policy', 'discovery')


def check(ok, error):
    if not ok:
        raise ValueError(error)


def bits(mask, length=32):
    check(len(mask)*4 == length, 'wrong panel width')
    return int(mask, 16).bit_count()


def routing(row, control):
    order = row['schedule']
    check(len(order) == 80 and set(order[:8]) == set(order[-8:]) == {'floor', 'mirror'} and
          not set(order[:8]).intersection(order[8:-8]) and len(set(order)) == 8, 'subject order')
    ref = row['arms']['diagnose']
    previous = {}
    repeat = {x[0]: x for x in ref['returns']}
    check(len(repeat) == len(ref['returns']) == 72, 'missing returns')
    for mode, a in row['arms'].items():
        paths = 2
        check(len(a['events']) == 80 and a['steps'] == (0 if mode == 'none' else 80)
              and 0 <= a['route_steps'] <= a['steps'] and 0 <= a['taught'] <= 1920, 'practice')
        for j, event in enumerate(a['events']):
            ix, action, tried, held, hits, transfer, changed, paid = event
            if mode == 'diagnose':
                w = order[j]
                if w in previous:
                    _, old, pre, oracle, frozen, fixed, actual, best = repeat[j]
                    check(previous[w] == old and all(0 <= k < paths for k in (old, pre, oracle)),
                          'unavailable earlier path')
                    check(bits(best) >= max(bits(actual), bits(fixed)) and bits(frozen) <= 32,
                          'oracle mismatch')
                    check(old != pre or fixed == actual, 'same route drift')
                previous[w] = ix
            check(paid == ref['events'][j][-1] and paid in (0, 1)
                  and tried in ((1, 5) if paid else (0,)), 'teaching cost')
            check(action in range(6) and (not action or (paid and (action == 1 or tried == 5))),
                  'invalid extension')
            paths += int(bool(action))
            check(0 <= ix < paths and held in (0, 1) and changed in (0, 1) and
                  0 <= hits <= 32 and 0 <= transfer <= 32, 'application')
        check(paths == a['paths']+2 and a['scores']['neural'] ==
              [sum(e[k] for e in a['events']) for k in (4, 5)], 'incomplete trajectory')
    check(len(ref['jobs']) == 80 and all(j == i and 0 <= source <= i and op in ('apply', 'route')
          for i, (j, source, op) in enumerate(ref['jobs'])), 'future rehearsal')
    check(sum(v[2] == 'route' for v in ref['jobs']) == ref['route_steps'], 'route steps')
    for record in (row, control):
        p = record['proof']
        check(p['changed_router'] and p['changed_paths'] and 0 <= p['changed_questions'] <= 79-p['removed'],
              'dependent withdrawal')
    c = control['arms']
    check(c['neural']['receipt'] == ref['receipt'] and c['neural']['chosen'] == [v[0] for v in ref['events']]
          and c['neural']['bought'] == sum(v[7] for v in ref['events']), 'trajectory control')
    check(0 <= c['guard']['deviations'] <= c['guard']['trust'] < 80 and
          c['brier']['trust'] == 0, 'guard policy')


def sharing(row, veto):
    a = row['arms']
    check(row['proof']['cold_recovery'] and row['proof']['originals_preserved']
          and a['full']['weight_bytes'] == row['cold_archive_bytes'], 'cold recovery')
    size = a['shared']['weight_bytes']
    check(0 <= size-a['budget']['weight_bytes'] < row['cold_archive_bytes']//9 and
          a['repair']['weight_bytes'] == a['random_guard']['weight_bytes'] == veto['weight_bytes'] == size
          and row['training_answers'] == {'active': 128, 'random': 128}, 'sharing cost')
    for arm in a.values():
        for panel in arm['scores'].values():
            check(panel['route'] in arm['ids'] and bits(panel['mask']) == panel['hits'], 'pair evidence')
    for k, v in veto['scores'].items():
        for mode in ('repair', 'shared'):
            s = a[mode]['scores'][k]
            check(v[mode] == [s['route'], s['mask']], 'different comparison state')
        check(all(bits(v['oracle'][1]) >= bits(m[1]) for m in v.values()), 'shared oracle')
        for mode, key in [('shared', 'default'), ('repair', 'repair')]:
            c = row['attribution'][k][key]
            check(c['original'] == a['full']['scores'][k]['hits'] and
                  c['routed'] == a[mode]['scores'][k]['hits'], 'attribution total')
            for name, old, new in [('weights', 'original', 'at_original_route'),
                                   ('routing', 'at_original_route', 'routed')]:
                check(c[new]-c[old] == c[name]['gained']-c[name]['lost'], 'attribution')


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11z.json'), parents)
    check([r['trial'] for r in parents] == [*range(9521, 9537), *range(10521, 10537)]
          and len({r['parent'] for r in parents}) == 32, 'origins')
    groups = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11z.json'), result, trial)
        groups.append(result['rows'])
        for pair in result['comparisons'].values():
            check(len(pair) == 2 and all(r['wins']+r['ties'] <= 16 and
                r['passed'] == (r['wins'] >= 9 and r['delta'] > 0) for r in pair), 'paired rule')
    for parent, q, n, s, r, p, v, c, d in zip(parents, *groups, strict=True):
        for row in (q, n, s, r, p, v, c, d):
            proof = row['proof']
            check(proof['parent'] == parent['parent'] and row['seed'] == parent['trial']
                  and proof['core_checked'] == 1024 and proof['private_checked'] == 256
                  and proof['core'] == r['proof']['core'] and proof['private'] == r['proof']['private']
                  and proof['restart'] and proof['withdrawal'], 'protection')
        for offer in q['results'].values():
            check(offer['responses'] == 32, 'questions')
            for name, growth in offer['growth'].items():
                check(growth['expanded'] == (growth['mean_error'] >= .055 or
                      (name == 'conflict' and growth['conflict'])) and
                      (not growth['used'] or growth['expanded']) and
                      0 <= growth['changed_pairs'] <= offer['flips'] <= 128 and
                      0 <= growth['unchanged_pairs'] <= 128-offer['flips'], 'growth')
        for scores in n['scores'].values():
            check(all(0 <= a['correct'] <= a['total'] == 256 for a in scores.values()), 'new inputs')
        for scores in p['scores'].values():
            check(all(bits(h, 256) <= 256 for h in scores.values()), 'products')
        for scores in d['scores'].values():
            check(scores['given']['index'] == 96 and all(0 <= m['index'] < 102 and
                  bits(m['mask'], 256) == m['hits'] for m in scores.values()), 'blind selection')
        sharing(s, v)
        routing(r, c)
    print('PT11Z matched eight trials, 32 lines, budgets, routing, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
