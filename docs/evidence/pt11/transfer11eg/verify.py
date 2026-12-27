#!/usr/bin/env python3
"""Verify archived replay bytes and independent arithmetic; no network needed."""
import hashlib
import json
from pathlib import Path
import sys

FILES = ('budget.json', 'inputs.json', 'durable.json', 'worlds.json', 'more.json', 'axis.json', 'joined.json', 'places.json', 'repaired.json')
GROUPS = ('people', 'objects', 'places')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(directory):
    directory = Path(directory)
    index = json.loads((directory / 'index.json').read_bytes())
    require(index['schema'] == 'vw-eg-index-1', 'index schema')
    require(set(index['files']) == set(FILES), 'index filenames')
    data = {}
    for name in FILES:
        raw = (directory / name).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == index['files'][name]['replay'], name + ': digest')
        data[name] = json.loads(raw)
        if name != 'durable.json':
            require(type(data[name].get('published')) is int and data[name]['published'] == 0, name + ': published')
    b, i, d, w, m = (data[n] for n in FILES[:5])
    require(b['schema'] == 'vw-eg-1' and i['schema'] == 'vw-eg3-1', 'EG schema')
    require(b['donor_removed'] is True and i['donor_removed'] is True, 'donor')
    require(set(b['groups']) == set(i['results']) == set(GROUPS), 'groups')
    for group in GROUPS:
        g = b['groups'][group]
        for mode, arms in g['arms'].items():
            for name, row in arms.items():
                require(len(row) == 11 and all(type(v) is int and v >= 0 for v in row[:10]), group + ': row')
                q, bits, prompt, approved, supplied, disputed, size, correct, wrong, false, host = row
                require(approved + supplied <= 16 and disputed == 0 and wrong == false == 0, group + ': counts')
                require(correct == 15 * (approved + supplied), group + ': word arithmetic')
                if host is not None:
                    require(host[0] == 60 * (approved + supplied) and host[1] == 0, group + ': host')
                require((mode == 'bits' and bits <= 15) or (mode == 'calls' and q <= 8),
                        group + ': budget')
        row = g['arms']['bits']['inputs']
        result = i['results'][group]
        require(result['links'] == row[3] and result['size'] == row[6] and result['words'] == row[7:10] and result['host'] == row[10] and result['inputs'] == g['trace']['inputs'], group + ': EG3 mismatch')
        trace = g['trace']
        require(trace['calls'] == len(trace['pieces']) == 40 and trace['tokens'] == sum(trace['pieces']) + trace['calls'], group + ': trace')
    t = i['trace']
    require(t['calls'] == len(t['pieces']) == 120 and t['tokens'] == sum(t['pieces']) + t['calls'], 'EG3 trace')
    require(d['schema'] == 'vw-ej-1' and d['charged'] == d['effects'] and d['calls'] == d['effects'] + 1 and len(d['path']) == len(set(d['path'])), 'durable')
    require(w['schema'] == 'vw-eh-1' and set(w['arms']) == {'two', 'one', 'first', 'invert', 'none'}, 'worlds schema')
    def wins(level):
        main = w['arms']['two'][level]
        return not (main['false'] or main['wrong']) and all(main['right'] > w['arms'][k][level]['right'] and main['cost'] < w['arms'][k][level]['cost'] for k in ('none', 'first'))
    require(w['success'] == (wins('context') and wins('host')), 'worlds success')
    require(m['schema'] == 'vw-eh2-1' and len(m['selected']) == len(set(m['selected'])) == 8, 'more selection')
    for result in m['results'].values():
        for label in ('new', 'previous'):
            x = result[label]
            active = x['arms']['active']
            costs = x['random_costs']
            require(len(costs) == 32 and x['mean'] == sum(costs) / 32, 'more mean')
            require(x['retained'] == (not (active['lost'] or active['new_errors'])), 'more retained')
            require(x['wins'] == (x['retained'] and active['cost'] < min(x['arms']['base']['cost'], x['arms']['first']['cost'], x['mean'])), 'more wins')
        require(result['success'] == (result['new']['wins'] and result['previous']['retained']), 'more success')
    axis, joint, places, fixed = (data[n] for n in FILES[5:])
    require(axis['schema'] == 'vw-eh3-1' and axis['donor_removed'] is True, 'axis')
    require(i['reference'] == index['files']['budget.json']['replay'], 'reference')
    for row in [v[level] for v in w['arms'].values() for level in ('context', 'host')] + [
            a for g in axis['groups'].values() for a in g.values()] + [
            a for r in m['results'].values() for group in ('new', 'previous')
            for a in r[group]['arms'].values()] + list(m['host'].values()) + [axis['host']]:
        require(row['cost'] == row['wrong']*5+row['false']*4+row['absent'], 'cost')
    for group, values in axis['groups'].items():
        size = 24 if group == 'blind' else 20
        for row in values.values():
            require(row['right']+row['wrong']+row['absent'] == size, 'axis count')
    blind = axis['groups']['blind']
    a = blind['native']
    win = a['cost'] < min(blind[k]['cost'] for k in ('none', 'base', 'veto', 'random', 'shuffled', 'spelling'))
    retained = all(not (v['native']['lost'] or v['native']['new_errors']) for v in axis['groups'].values())
    require(axis['success'] == (win and retained and not a['false'] and not a['wrong']), 'axis verdict')
    require(axis['host']['right'] == 192*a['right'], 'axis host')
    require(joint['schema'] == 'vw-ei-1' and joint['simulated'] is True, 'integration')
    arms = joint['arms']
    require(3*sum(v['cases'] for v in arms.values()) == joint['invocations'] == 4608, 'queries')
    require(len(joint['rejected']) == 13 and set(joint['rejected'].values()) == {96}, 'gates')
    for name, row in arms.items():
        if name in ('clean', 'restored'):
            require(row['complete'] == row['cases'] and row['errors'] == 0, name)
        elif name == 'correlated':
            require(row['false_pair'] == row['cases'] == 96, name)
        else:
            require(row['missed'] == row['cases'] and row['errors'] == 0, name)
    require(places['baseline'] == fixed['baseline'], 'same location control')
    for trial in (places, fixed):
        for arm in ('baseline', 'current'):
            row = trial[arm]
            vals = row['outcomes']
            require(row['excluded'] == [0] and vals == row['all_forms'][1:] and len(vals) == 19,
                    'held out forms')
            require(row['cost'] == 5*vals.count('x')+4*vals.count('!')+vals.count('-')
                    and row['host']['cost'] == 48*row['cost'] and row['host']['right'] == 48*vals.count('+'),
                    'location costs')
        before, after = trial['baseline'], trial['current']
        safe = True
        for old, new in [(v['before'], v['after']) for v in trial['retained'].values()] + [
                (before['outcomes'], after['outcomes'])]:
            safe &= all(not (x == '+' and y != '+' or x != 'x' and y == 'x')
                        for x, y in zip(old, new, strict=True))
        require(trial['success'] == (safe and trial['quay'] and '!' not in after['all_forms']
                                      and after['cost'] < before['cost']), 'location verdict')
    require(fixed['relative'] == dict(correct=512, blocked=768, errors=0), 'relative controls')
    return '9 reports verified. Source provenance and execution require separate review.'


if __name__ == '__main__':
    try:
        print(check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print('FAIL:', exc, file=sys.stderr)
        sys.exit(1)
