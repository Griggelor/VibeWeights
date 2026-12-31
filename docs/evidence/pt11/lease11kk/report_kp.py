"""Summarize verified KP archives. One row per arm, never treat schools as new images."""
from collections import Counter
import json
from pathlib import Path
import sys


NAMES = ['own', 'two', 'three', 'agree', 'learned', 'price4', 'pooled']


def totals(records):
    out = {}
    for key in NAMES:
        rows = [r['arms'][key] for r in records]
        for row, record in zip(rows, records, strict=True):
            hit, win, loss, repair, damage, changes = row
            if (any(type(v) is not int or v < 0 for v in row)
                    or hit != record['arms']['own'][0]+win-loss
                    or hit != record['arms']['agree'][0]+repair-damage
                    or repair + damage > changes):
                raise ValueError('inconsistent KP effects')
        out[key] = [sum(v) for v in zip(*rows, strict=True)]
    return out


def report(source):
    schools = source['schools']
    name = source['name']
    start = dict(uci=28200, fashion=28208, kmnist=28216)[name]
    if ([s['seed'] for s in schools] != list(range(start, start+8))
            or any(len(s['lessons']) != 6 or len(s['refit']) != 6 for s in schools)):
        raise ValueError('incomplete KP school history')
    for school in schools:
        before, single, none = (school[k]['arms'] for k in ('before', 'single', 'none'))
        if (before['learned'] != before['agree'] or single['two'] != single['agree']
                or any(none[k] != none['own'] for k in NAMES)
                or school['after']['arms']['own'][:3] != [none['own'][0], 0, 0]):
            raise ValueError('KP prior or withdrawal mismatch')
        for path in ('lessons', 'refit'):
            net = 0
            for entry in school[path]:
                net += entry['arms']['three'][0] - entry['arms']['two'][0]
                if sum(win-loss for win, loss in entry['counts']) != net:
                    raise ValueError('KP training evidence inconsistent with the two duels')
    print(name, 'images', source['size'], 'applications per exam', 8*source['size'])
    print('transfer bytes and training uses', *(sum(s[k] for s in schools) for k in ('transfer','uses')))
    for state in ('before', 'lessons', 'after', 'refit', 'single', 'none'):
        records = [s[state] for s in schools]
        training = state in ('lessons', 'refit')
        if training:
            records = [item for steps in records for item in steps]
        rows = totals(records)
        print(state, 'dots', sum(s['dots'] for s in records))
        if not training:
            print('measured bytes KP KE compact',
                  *(sum(s[k] for s in records) for k in ('bytes', 'agree_bytes', 'compact')))
        print('arm hits gain loss vs_agree_gain vs_agree_loss changes')
        for k, row in rows.items():
            print(k, *row)
        if state == 'after':
            delta = [s['arms']['learned'][0]-s['arms']['agree'][0] for s in records]
            wins, losses = sum(x > 0 for x in delta), sum(x < 0 for x in delta)
            hits, _, _, repair, harm, _ = rows['learned']
            ok = wins >= 5 and repair >= 4*harm and all(hits > rows[k][0] for k in NAMES[1:4])
            print('schools', delta, 'wins losses ties', wins, losses, 8-wins-losses,
                  'R-4H', repair-4*harm, 'criterion', ok)
            print('learned masks', sorted(Counter(s['masks'][0] for s in records).items()))
    counts = [s['lessons'][-1]['counts'] for s in schools]
    print('calibration effects by group', [[sum(v[i][j] for v in counts) for j in (0, 1)]
                                            for i in range(4)])
    print('empty groups', sum(not any(group) for v in counts for group in v))
    return ok


if __name__ == '__main__':
    paths = [Path(p) for p in sys.argv[1:]] or [Path(__file__).with_name(f'kp_{name}.json')
                                              for name in ('uci', 'fashion', 'kmnist')]
    results = {}
    for path in paths:
        data = json.loads(path.read_bytes())
        results[data['name']] = report(data)
    if 'fashion' in results and 'kmnist' in results:
        print('KP external criterion', results['fashion'] and results['kmnist'])
