"""Reconcile the seven independently rerun trials with the recorded evidence."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read
from audit11z import check

TRIALS = ('course', 'practice', 'language', 'factors', 'compact', 'exceptions', 'counter')


def course(c, p):
    order = c['schedule']
    check(len(order) == 112 and order[:8] == ['floor', 'mirror']*4 and
          order[-8:] == ['mirror', 'floor']*4 and len(set(order)) == 10 and
          not set(order[8:-8]).intersection(order[:8]), 'pause')
    for arm, block in c['arms'].items():
        searches = block['search']
        check([e['j'] for e in searches] == [*range(8, 16), *range(20, 104, 8)], 'unequal teaching')
        n, capacity = 0, []
        for j in range(112):
            for e in searches:
                if e['j'] != j:
                    continue
                check(e['width'] == 102+(0 if arm == 'frozen' else n) and
                      all(0 <= k < e['width'] for k in e['inputs']), 'future dependency')
                check(e['tried'] == {'one': 12, 'nets': 3}.get(arm, 27) and
                      e['winner'] in e['candidate'] and
                      all(len(v) == 2 and max(v) <= 32 and min(v) >= 0
                          for v in e['candidate'].values()), 'proposal count')
                n += int(e['added'])
            capacity.append(n+2)
        routes = list(block['routes'].values())
        if arm == 'open':
            check(p['paths'] == block['paths'] and p['arms']['none'] == block['routes']['hybrid'],
                  'different practice reference')
            routes.extend(p['arms'].values())
        for r in routes:
            check(len(r['events']) == 112 and 0 <= r['known'] <= 2688, 'incomplete course')
            for j, (step, idx, new, shift, best, asks) in enumerate(r['events']):
                check(step == j and 0 <= idx < capacity[j] and 0 <= new <= best <= 32 and
                      0 <= shift <= 32 and len(asks) == len(set(asks)) == 4 and
                      min(asks) >= 0 and max(asks) < 64, 'application or query')
    for mode, r in p['arms'].items():
        jobs = r['jobs']
        if mode == 'hard':
            check(len(jobs) == 112 and all(0 <= k <= i for i, k in enumerate(jobs)), 'future practice')
        else:
            check(jobs == ([] if mode == 'none' else list(range(112))), 'coverage')


def language(l, f):
    check(l['proof']['sentence_restart'] and l['proof']['sentence_withdrawal']
          and l['sentences']['answers'] == 1024 and len(l['events']) == 80, 'sentence course')
    for s in (l, l['sentences']):
        for item in s['scores'].values():
            check(item['total'] == item['correct']+item['wrong']+item['abstain'], 'language totals')
        check(s['questions'] == s['scores']['question_random']['total']
              and s['state_digest'] != s['withdrawal_digest'], 'language withdrawal or cost')
    for arm in f['arms'].values():
        check(arm['answers'] == 1024 and all(0 <= a <= 12 and 0 <= b <= 4 and
              0 <= x <= 768 and 0 <= y <= 256 for a, b, x, y in arm['scores'].values()), 'pair totals')


def exception(a, b):
    for mode, r in a['results'].items():
        t = b['results'][mode]
        check(t['registration'] == r['registration'] and r['answers'] == t['answers'] == 112, 'query plan')
        for proposal in [r, *t['variants'].values()]:
            for obs in proposal['outcomes'].values():
                check(sum(v['n'] for v in obs.values()) == 512, 'exception panels')
                for v in obs.values():
                    check(v['baseline']+v['gained']-v['lost'] == v['correct'] <= v['n'], 'accounting')


def compact(s):
    check(s['proof']['cold_recovery'] and s['proof']['originals_preserved']
          and s['answers_per_guard'] == 128, 'archive')
    full = s['arms']['full']
    for arm in s['arms'].values():
        for key, v in arm['scores'].items():
            mask = int(v['mask'], 16)
            orig = int(full['scores'][key]['mask'], 16)
            delta = arm['changes_from_full'][key]
            check(mask.bit_count() == v['hits'] and (orig & ~mask).bit_count() == delta['lost']
                  and (mask & ~orig).bit_count() == delta['gained'], 'sharing')


def audit(folder):
    parents = read(folder/'lineage.json')
    match(read(ROOT/'lineage11aa.json'), parents)
    check([r['trial'] for r in parents] == [*range(10521, 10537), *range(11521, 11537)]
          and len({r['parent'] for r in parents}) == 32, 'origins')
    groups = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        if trial == 'course':
            expected = read(ROOT/'course_prior11aa.json')
            new = read(ROOT/'course_new11aa.json')
            match(expected['comparisons'], new['comparisons'])
            expected['rows'] += new['rows']
        else:
            expected = read(ROOT/f'{trial}11aa.json')
        match(expected, result, trial)
        groups.append(result['rows'])
        for pair in result['comparisons'].values():
            check(len(pair) == 2 and all(r['wins']+r['ties'] <= 16 and
                  r['passed'] == (r['wins'] >= 9 and r['delta'] > 0) for r in pair), 'paired rule')
    for parent, c, p, l, f, s, a, b in zip(parents, *groups, strict=True):
        for row in (c, p, l, f, s, a, b):
            proof = row['proof']
            check(proof['parent'] == parent['parent'] and row['seed'] == parent['trial']
                  and proof['core_checked'] == 1024 and proof['private_checked'] == 256
                  and proof['core'] == c['proof']['core'] and proof['private'] == c['proof']['private']
                  and proof['restart'] and proof['withdrawal'], 'protection')
        course(c, p)
        language(l, f)
        compact(s)
        exception(a, b)
    print('PT11AA matched seven trials, 32 lines, teaching, growth, replay, recovery and protection checks.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
