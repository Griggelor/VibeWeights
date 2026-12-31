"""JP summaries and post-hoc diagnostics. Never change selection or retrain on tests."""
from collections import Counter
import json
from pathlib import Path
import runpy
from statistics import median
import sys

HERE = Path(__file__).resolve().parent


def diagnostics(record, folder):
    data = runpy.run_path(str(HERE/'verify_jo.py'))['corpus'](folder)

    def key(x):
        return x.astype('<i2').tobytes()

    counts = {split: Counter(key(x) for group in domains.values() for intent in group for x in intent)
              for split, domains in data.items()}
    panel = {topic: [key(x) for intent in intents for x in intent[8:16]]
             for topic, intents in data['test'].items()}
    test = Counter(x for group in panel.values() for x in group)
    print('distinct vectors', {k: len(v) for k, v in counts.items()}, 'panel', len(test))
    print('overlaps', {k: sum(n for x, n in test.items() if v[x] > (k == 'test')) for k, v in counts.items()})
    paid = sum(x >= 2 for x in counts['train'].values())
    print('train nonunique values', paid)
    for name in ('without_train', 'unique'):
        valid = {t: [not counts['train'][x] and (name == 'without_train' or
                     (not counts['val'][x] and counts['test'][x] == 1)) for x in xs] for t, xs in panel.items()}
        used = [x for t, xs in panel.items() for x, keep in zip(xs, valid[t], strict=True) if keep]
        print(name, 'items', len(used), 'distinct', len(set(used)),
              'matches', [sum(counts[k][x] > (k == 'test') for x in used) for k in ('train', 'val', 'test')])
        new = sum(keep and i//8 in row['new'] for row in record['rows']
                  for i, keep in enumerate(valid[row['topic']]))
        print('new/old totals', new, len(used)*8-new)
        for arm in record['results']['totals']:
            scores = Counter()
            for row in record['rows']:
                stage = row['arms'][arm]['stages'][-1]
                for i, keep in enumerate(valid[row['topic']]):
                    if keep and int(stage['prediction'][i], 16) == i//8:
                        scores['new' if i//8 in row['new'] else 'old'] += 1
            print(arm, scores['new'], scores['old'], sum(scores.values()))


def report(record):
    for arm, totals in record['results']['totals'].items():
        first = [d for row in record['rows'] for d in row['arms'][arm]['discovery'] if d is not None]
        print(arm, 'first seen among discovered', len(first), median(first))
        for stage in totals:
            print(*(stage[key] for key in ('paid', 'paid_hits', 'found', 'complete', 'right', 'new', 'old', 'lost')))
    print('complete test', record['results']['passed'])
    for arm, conditions in record['results']['differences'].items():
        print(arm, *(conditions[k]['by_topic'] for k in ('new', 'right')))


if __name__ == '__main__':
    args = list(map(Path, sys.argv[1:]))
    if len(args) > 2:
        raise SystemExit('expected [record [CLINC150 directory]]')
    data = json.loads((args[0] if args else HERE/'jp.json').read_bytes())
    report(data)
    if len(args) == 2:
        diagnostics(data, args[1])
