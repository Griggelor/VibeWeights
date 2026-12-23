"""Reproduce the checked archive from GitHub Actions job logs or audit offline."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import numpy as np
from transfer11ar import DEST, evaluate, diagnose
from video11ah import SPLITS
from vibeweights.autonomy11an import require, digest

SEEDS = (16521, 16522, 17521, 17522)


def read(path):
    return json.loads(path.read_text())


def parse(paths):
    rows = defaultdict(list)
    for path in paths:
        for line in path.read_text().splitlines():
            for field, regex in (
                ('override', r"validate_override: .*'dory2.num_loops' = (\d+)"),
                ('effective', r'print_info: n_layer_all\s*= (\d+)'),
                ('peak_kb', r'Maximum resident set size \(kbytes\): (\d+)'),
            ):
                value = re.search(regex, line)
                if value:
                    rows['runtime'].append([field, int(value[1])])
            match = re.search(r'PT11AR ([A-Z]+) (\{.*\})$', line.strip())
            if match:
                rows[match[1].lower()].append(json.loads(match[2]))
    if 'core' in rows:
        rows['core'].sort(key=lambda v: v['seed'])
    return dict(rows)


def one(rows, seed):
    entry, = [r for r in rows if r['seed'] == seed]
    return entry


def check_movie(data):
    parents = read(DEST.parent/'exploration11ap/life.json')
    old = [r for r in read(DEST.parent/'depth11aq/run.json') if r['media'] == 'video']
    materials = {r['split']: r for r in data['data']}
    require(len(data['data']) == 3, 'wrong split count')
    for s, m in materials.items():
        require(set(m['people']) == SPLITS['cal' if s == 'dev' else s], 'unexpected people')
        require(m['videos'] <= m['rows'] <= 8*m['videos'], 'bad counts')
    for key in ('plan', 'grade', 'dream', 'teach', 'guard'):
        require(sorted(r['seed'] for r in data[key]) == list(SEEDS), key)
    rows = []
    for seed in SEEDS:
        plan, grade, dream, teach, guard = [one(data[k], seed)
                                            for k in ('plan', 'grade', 'dream', 'teach', 'guard')]
        source, parent = one(old, seed), one(parents, seed)
        for k in ('source', 'state', 'controller', 'student'):
            require(guard[k] == source[k], 'AQ mutation')
        require(plan['state'] == source['state'] and plan['source'] == guard['source'] ==
                parent['seals'][-1] and guard['origin'] == parent['origin'], 'AP mutation')
        require(int(np.argmin(plan['dev'])) == plan['fixed'], 'fixed choice')
        sequence = []
        for r in data['choice']:
            if r['seed'] == seed:
                require(r['offset'] == len(sequence), 'missing choices')
                sequence.extend(r['values'])
        require(len(sequence) == materials['test']['rows'], 'incomplete record')
        for col, key in enumerate(('choices', 'simple')):
            require(np.bincount([r[col] for r in sequence], minlength=5).tolist() == plan[key],
                    'inconsistent routing')
        require(all(len(r) == 7 and min(r[2:]) >= 0 and
                    r[2+r[0]] == min(r[2:]) for r in sequence), 'wrong predicted winner')
        groups = grade['groups']
        n, overall, counts = groups['all']
        people = [groups[str(i)] for i in SPLITS['test']]
        require(n == len(sequence) == sum(r[0] for r in people), 'subject coverage')
        require(counts == plan['choices'] == np.sum([r[2] for r in people], axis=0).tolist(),
                'subject votes')
        np.testing.assert_allclose(np.average([r[1] for r in people], axis=0,
                                             weights=[r[0] for r in people]), overall, atol=1e-14)
        for size, errors, counts in groups.values():
            require(sum(counts) == size > 0 and len(errors) == 8 and
                    errors[plan['fixed']] == errors[5] and min(errors) >= 0, 'bad group')
        require(sum(teach['sizes']) == materials['train']['rows'] and
                sum(teach['counts']) == teach['sizes'][1], 'practice coverage')
        arms = dream['arms']
        require(set(arms) == {'deep', 'swap', 'choice', 'real', 'skip'}, 'control missing')
        np.testing.assert_allclose(arms['skip']['before'][:2], [overall[2], groups['active'][1][2]])
        rows.append((overall, arms, groups))
    return dict(errors=np.mean([r[0] for r in rows], axis=0).tolist(),
                subjects_better_than_both=[sum(g[str(i)][1][7] < min(g[str(i)][1][5:7])
                                               for i in SPLITS['test']) for _, _, g in rows],
                dream={key: {stage: np.mean([r[1][key][stage] for r in rows], axis=0).tolist()
                             for stage in ('before', 'after')} for key in rows[0][1]})


def derive(data):
    require(data['core'] == read(DEST.parent/'depth11aq/core.json'), 'protected pupil drift')
    transfer = evaluate(data['guest'])
    # The public layer accessor counts physical weights. The model loader
    # prints the effective layout after applying the metadata override.
    runtime = data['runtime']
    require(len(runtime) == 9, 'missing runtime trace')
    for j, k in enumerate((1, 2, 4)):
        require(runtime[3*j:3*j+2] == [['override', k], ['effective', 28+24*k]] and
                runtime[3*j+2][0] == 'peak_kb' and runtime[3*j+2][1] > 0 and
                transfer['sources'][str(k)]['layers'] == [52], 'loop override drift')
    require(len({tuple(r['ids']) for r in data['guest']}) == 1, 'inconsistent tokenizer')
    result = check_movie(data)
    require(transfer['results']['direct']['correct'] == 480, 'reference failure')
    return dict(transfer=transfer, diagnosis=diagnose(transfer), summary=dict(video=result, transcript=digest(data['guest'])))


def main():
    if len(sys.argv) > 1:
        data = parse([Path(p) for p in sys.argv[2:]])
        extra = derive(data)
        path = Path(sys.argv[1])
        path.mkdir(parents=True, exist_ok=True)
        for name, rows in {**data, **extra}.items():
            with (path/(name+'.json')).open('x') as out:
                if name == 'choice':
                    out.write('[\n' + ',\n'.join(json.dumps(r, allow_nan=False, sort_keys=True,
                              separators=(',', ':')) for r in rows) + '\n]\n')
                else:
                    out.write(json.dumps(rows, sort_keys=True, allow_nan=False, ensure_ascii=False,
                                         indent=2) + '\n')
    else:
        data = {p.stem: read(p) for p in DEST.glob('*.json')}
        for name, record in derive(data).items():
            require(record == data[name], 'archive drift ' + name)
    print('PT11AR verified, three guest depths, four paired continuations')


if __name__ == '__main__':
    main()
