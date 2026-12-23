"""Audit PT11AS from runner logs or replay the checked-in evidence without a guest."""
import json
from pathlib import Path
import re
import sys
import numpy as np
from life11as import AR, DEST, SEEDS, bank, digest, encode, require, target
from study11as import study, deploy, crosscheck
from revisit11as import revisit, compare_history
from video11ah import SPLITS


def read(path):
    return json.loads(path.read_text())


def parse(paths):
    data = {}
    for p in paths:
        for line in p.read_text().splitlines():
            match = re.search(r'PT11AS ([A-Z]+) (\{.*\})$', line.strip())
            if match:
                data.setdefault(match[1].lower(), []).append(json.loads(match[2]))
            if 'validate_override:' in line and 'dory2.num_loops' in line:
                data['override'] = int(line.split('=')[-1])
            if 'print_info: n_layer_all ' in line:
                data['layers'] = int(line.split('=')[-1])
            if 'Maximum resident set size (kbytes):' in line:
                data['peak_kb'] = int(line.split(':')[-1])
    for key in ('core', 'course', 'clock'):
        data[key].sort(key=lambda row: row['seed'])
    return data


def one(rows, **criteria):
    item, = (r for r in rows if all(r[k] == v for k, v in criteria.items()))
    return item


def video(data):
    parents = read(AR/'dream.json')
    require(len(data['video']) == len(data['alloc']) == 8 and len(data['line']) == 4, 'video size')
    for s in SEEDS:
        parent = one(parents, seed=s)['arms']['choice']['seal']
        require(one(data['line'], seed=s)['seal'] == parent, 'restored branch')
    for split, expected in [('train', SPLITS['train']), ('dev', SPLITS['cal']),
                            ('test', SPLITS['test']), ('external', {0})]:
        item = one(data['material'], split=split)
        require(set(item['people']) == expected and sum(item['events']) == item['rows'],
                'unexpected split')
    summary = {}
    for split in ('test', 'external'):
        means = {}
        material = one(data['material'], split=split)
        for s in SEEDS:
            plan = one(data['alloc'], seed=s, split=split)
            groups = one(data['video'], seed=s, split=split)['groups']
            n = material['rows']
            masks = []
            for part in data['order']:
                if part['seed'] == s and part['split'] == split:
                    require(part['offset'] == len(masks) and len(part['scores']) == len(part['masks']),
                            'decision order')
                    masks.extend(part['masks'])
            require(digest(masks) == plan['allocation'] and len(masks) == plan['count'] == n,
                    'uncertified decisions')
            require(plan['calls'] == n//4 and set(np.ravel(masks)) <= {0, 1}, 'bad quota')
            for pos in range(0, n, 16):
                batch = masks[pos:pos+16]
                require(np.all(np.sum(batch, 0) == len(batch)//4), 'extra computation')
            require([groups['event'+str(i)][0] for i in range(4)] == material['events'], 'event count')
            require(groups['change'][0] == sum(material['events'][1:]), 'change count')
            require(groups['all'][0] == n and groups['all'][2] == [n//4]*3, 'wrong denominator')
            for prefix in ('event', 'person'):
                subset = [v for k, v in groups.items() if k.startswith(prefix) and v[0]]
                require(sum(v[0] for v in subset) == n, 'incomplete groups')
                np.testing.assert_array_equal(np.sum([v[2] for v in subset], 0), groups['all'][2])
                np.testing.assert_allclose(np.average([v[1] for v in subset], axis=0,
                                                      weights=[v[0] for v in subset]), groups['all'][1])
            for name, (size, values, _) in groups.items():
                if size:
                    require(len(values) == 4 and np.isfinite(values).all() and min(values) >= 0, 'loss')
                    means.setdefault(name, []).append(values)
                else:
                    require(values is None, 'empty event')
        summary[split] = {k: np.mean(v, 0).tolist() for k, v in means.items()}
    return summary


def courses(data):
    guests = bank(data['guest'])
    require(data['core'] == read(AR/'core.json'), 'protected state mismatch')
    require(data['override'] == 4 and data['layers'] == 124 and data['peak_kb'] > 0, 'guest runtime')
    summary = {}
    for seed in SEEDS:
        metrics, run = study(seed, guests)
        teacher_off = deploy(metrics, run)
        metrics['diagnostic'] = crosscheck(teacher_off)
        course = one(data['course'], seed=seed)
        for key in ('trace', 'library', 'scores'):
            require(course[key] == metrics['life'][key], 'live course differs '+key)
        require(course['method'] == [v['path'] for v in metrics['methods']] and
                course['diagnostic'] == metrics['diagnostic'], 'application drift')
        require(one(data['clock'], seed=seed)['seconds'] > 0, 'timer')
        require(len(run['trace']) == 1152, 'missing observation')
        require(all(r['mode'] != 'guest' or (r['i'] < 8 and r['t'] < 12)
                    for r in run['trace']), 'late access')
        # Reconstruct the course without any policy restart as a separate check.
        from life11as import play
        require(run == play(seed, guests, resume=False), 'restart drift')
        again = revisit(seed, run)
        again['history'] = compare_history(seed, run)
        require(again['arms']['none'] == again['history']['retained']['final'], 'wrong state')
        summary['line'+str(seed)] = dict(metrics=metrics, followup=again,
                                          policy=run['policy'], state=teacher_off)
        summary['trace'+str(seed)] = run['trace']
    return summary


def save(path, key, value):
    with (path/(key+'.json')).open('x') as out:
        if key.startswith('trace') or key == 'order':
            out.write('[\n'+',\n'.join(encode(r) for r in value)+'\n]\n')
        else:
            out.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')


def summarize(data, evidence):
    """Report denominators, controls and exposure to real vs simulated feedback."""
    from collections import Counter
    from life11as import LABELS
    lines = [evidence['line'+str(seed)] for seed in SEEDS]
    metrics = [v['metrics'] for v in lines]
    courses = [v['life'] for v in metrics]
    traces = [t for seed in SEEDS for t in evidence['trace'+str(seed)]]
    calls = [r for r in traces if r['mode'] == 'guest']
    clocks = {(r['world'], r['row']): r['seconds'] for r in data['guest']}
    logits = bank(data['guest'])
    guests = dict(tokens=sum(r['tokens'] for r in data['guest']),
                  measured_seconds=round(sum(clocks.values()), 6),
                  logical_seconds=round(sum(clocks[r['i'], r['row']] for r in calls), 6),
                  confirmed_by_hints={str(n): sum(int(logits[r['world'], r['row']] ==
                        target(r['world'], False)[r['row']]) for r in data['guest']
                        if r['visible'] == n) for n in (2, 3)})
    first = {k: np.sum([c['scores'][k] for c in courses], 0).tolist() for k in LABELS}
    part = {k: np.sum([r[-3:] for c in courses for r in c['forks']
                       if r[0] < 8 and r[1] == k], 0).tolist() for k in LABELS}
    generations = {k: np.sum([c[k] for c in courses], 0).tolist()
                   for k in ('prior', 'final', 'stable', 'changed', 'corrections', 'confirms', 'rejected')}
    method = {k: np.sum([r[k]['correct'] for row in metrics for r in row['methods']], 0).tolist()
              for k in ('test', 'later')}
    method['own_rules'] = np.sum([v['diagnostic']['counts'] for v in metrics], (0, 1)).tolist()
    dreams = {k: {step: np.sum([m['sleep']['arms'][k][step][:4] for m in metrics], 0).tolist()
                  for step in ('before', 'old', 'new')} for k in ('dream', 'replay', 'swap', 'skip')}
    extra = {k: np.sum([l['followup']['arms'][k] for l in lines], 0).tolist()
             for k in ('none', 'random', 'oldest', 'conflict')}
    extra['questions'] = sum(len(l['followup']['proposed']) for l in lines)
    for k in ('retained', 'reset'):
        extra[k] = {key: np.sum([l['followup']['history'][k][key] for l in lines], 0).tolist()
                    for key in ('final', 'actions', 'corrections')}
    return dict(guest=guests, actions=dict(Counter(t['mode'] for t in traces)),
                first=first, first_eight=part, trajectory=generations, method=method,
                dream=dreams, followup=extra, video=video(data))


def main():
    if len(sys.argv) > 1:
        data = parse([Path(name) for name in sys.argv[2:]])
        extra = courses(data)
        extra['summary'] = summarize(data, extra)
        dest = Path(sys.argv[1])
        dest.mkdir(exist_ok=True, parents=True)
        for k, v in {**data, **extra}.items():
            save(dest, k, v)
    else:
        data = {p.stem: read(p) for p in DEST.glob('*.json')}
        extra = courses(data)
        extra['summary'] = summarize(data, extra)
        for k, v in extra.items():
            require(encode(v) == encode(data[k]), 'archive drift '+k)
    print('PT11AS verified: four lineages, 4608 decisions, follow-up, teacher-off and video')


if __name__ == '__main__':
    main()
