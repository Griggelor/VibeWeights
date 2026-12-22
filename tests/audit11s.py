"""Reproduce all reported counts and independently enforce cross-trial contracts."""
from pathlib import Path
import sys
from audit11q import ROOT, match, read

TRIALS = ('short', 'questions', 'path', 'recall', 'source', 'separation')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def audit(folder):
    parents = read(ROOT/'course11r.json')['rows']
    runs = []
    for trial in TRIALS:
        result = read(folder/f'{trial}.json')
        match(read(ROOT/f'{trial}11s.json'), result, trial)
        runs.append(result['rows'])
    check(len(parents) == len({p['proof']['parent'] for p in parents}) == 32, 'lineage')
    for parent, *group in zip(parents, *runs, strict=True):
        short, questions, path, recall, source, separation = group
        for row in group:
            check(row['seed'] == parent['seed'] and row['lessons'] == parent['lessons'], 'ancestry')
            for field in ('parent', 'core', 'private', 'private_checked', 'core_checked'):
                match(row['proof'][field], parent['proof'][field])
        for r in (path, source):
            check(r['proof']['restart'] and r['proof']['withdrawal'], 'broken replay')
        for w, result in short['worlds'].items():
            for mode, a in result['arms'].items():
                check(a['confirmed'] == (32 if mode.endswith('repeat') else 256), 'teaching cost')
            for arm in questions['worlds'][w].values():
                c = arm['costs']
                check(c['paid'] == c['feedback'] == 256 and c['inspected'] == 512
                      and c['attempts'] == c['inspected']+c['rejected']
                      and c['unused'] == 384 and c['predictions'] == 6144, 'question budget')
        for mode, arm in path['arms'].items():
            check(arm['paid'] == 384 and len(arm['actions']) == 12, 'choice budget')
            check(arm['branches'] == (60 if mode in ('adaptive', 'budget') else 12), 'wrong paths')
            if mode in ('full', 'even'):
                check(arm['width'] == path['arms']['adaptive']['width'], 'width mismatch')
        for world in recall['worlds'].values():
            check(world['questions']['inspected'] == 768, 'mismatched examples')
            for mode, a in world['arms'].items():
                check(len(a['track']) == 12, 'missing trajectory')
                if mode == 'no_return':
                    check(set(a['track']) == {-1}, 'archive leak')
                if mode == 'no_bounce':
                    check(not set(a['track']) & {2, 9, 11, 18}, 'excluded snapshot')
        for name, a in separation['arms'].items():
            check(0 <= a['both'] <= min(a['low'], a['high']) <= 128, 'separation coverage')
            if name in recall['worlds']['floor']['arms']:
                ref = recall['worlds']['floor']['arms'][name]
                for k in ('conflict', 'common', 'old', 'change', 'stable'):
                    match(ref[k], a[k])
        for arm in source['arms'].values():
            check(arm['audits'] == 576 and arm['audit_windows'] == 64 and
                  arm['net'] == 100*arm['hits']-4*arm['paid'], 'source budget')
            check(arm['wrong'] == arm['missed']+arm['paid']-arm['unnecessary'], 'missing answer')
    print('PT11S matched all six trials, 32 lines, question budgets and withdrawal proofs.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
