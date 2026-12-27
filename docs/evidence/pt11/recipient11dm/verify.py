"""Offline cross-checks for the archived experiments, independent of the model code.

Recompute counts and acceptance rules before checking the pinned replay bytes.
This verifies a local snapshot, not the authenticity of the remote service.
"""
from collections import Counter
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re


NAMES = 'gaps lineage reference host contrast confirm remedy'.split()
# The index alone could be rewritten along with the reports. Keep the original
# replay commitments here as well, including fields not derivable from totals.
REPLAY = {
    'remedy': '802a2569fef385c3eef74966b63010b10ef0677e4be778d05f1c5a054fb37469',
    'contrast': '24ca9a358def3f6f6e1f9212e632dd3deae197b362e36135f87884fc30d53b85',
    'confirm': 'fd4a9405f6ac1b27893241588999a6c0c250ccdff59e36e3ba4cd9535bf7252b',
    'gaps': '0a36b8b94f8df591fe4960c49f1417609a94e24657623f3fc4422bfcf19c6741',
    'lineage': '14ec07002072458c3ac3fe091f6375c006e97c122f1e5a6d265057be28fc0156',
    'reference': 'c74fe4f745ba667fc35f5a0f29d28b744c97ced81857222cde62b9aa2c5037e8',
    'host': '53f0fc19fe9602c598115b40e34c2d1dd08638c2f64a1be4624d34c1d39012a2',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(raw):
    def unique(items):
        data = dict(items)
        require(len(data) == len(items), 'duplicate JSON key')
        return data

    result = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    json.dumps(result, allow_nan=False)
    return result


def natural(n):
    return type(n) is int and n >= 0


def check_gaps(data):
    cols = ['correct', 'wrong', 'missed', 'refused']
    arms = data['arms']
    require(data['columns'] == cols and set(arms) == set('frozen none local lesson raw stable'.split()),
            'DM inventory')
    require(data['retained'] == 23088 and data['calls'] == dict(raw=0, stable=0), 'DM retention/access')
    for key, arm in arms.items():
        tables = arm['per_template'], arm['per_pair']
        for table, size in zip(tables, (24, 16)):
            require(len(table) == size and all(len(row) == 4 and all(map(natural, row))
                    and sum(row) == 768//size for row in table), 'DM partitions '+key)
        totals = [list(map(sum, zip(*table))) for table in tables]
        require(totals[0] == totals[1] and totals[0][:2] == [arm['correct'], arm['wrong']],
                'DM totals '+key)
        for name, start, end in [('event', 0, 12), ('negation', 12, 15), ('report', 15, 18),
                                 ('missing', 18, 21), ('ambiguous', 21, 24)]:
            counts = map(sum, zip(*tables[0][start:end]))
            require(arm['kinds'][name] == {k: v for k, v in zip(cols, counts) if v}, 'DM '+name)
        require(sum(arm['paths'].values()) == 768 and arm['used'] == 0, 'DM paths')
    for key in ('lesson', 'raw', 'stable'):
        require(all(arms[key][k] == v for k, v in arms['local'].items())
                and arms[key]['benefit'] is False, 'DM inactive supplement')
    require((arms['frozen']['wrong'], arms['local']['wrong'], arms['local']['correct']) ==
            (320, 96, 352), 'DM baseline')


def check_lineage(data, gaps):
    roles, bindings = data['roles'], data['bindings']
    r, b = roles['results'], bindings['results']
    require(roles['questions'] == [6, 2] and bindings['answers_per_arm'] == 32, 'DN budget')
    for row in [*r.values(), *b.values()]:
        values = [row[k] for k in ('correct', 'wrong', 'abstain')]
        require(all(map(natural, values)) and sum(values) == 1024, 'DN partition')
    require(r['parent'] == r['conflict'] == r['shared'] and r['unguarded'] == r['false_lineage']
            and r['unguarded']['wrong'] == 128 and r['corrected']['wrong'] == 0
            and all(v['old_lost'] == 0 for v in r.values()), 'DN role controls')
    require(r['restored'] == r['both'] and r['both']['pin'] == gaps['reader']
            and r['both']['correct'] == 1024 and r['withdrawn']['correct'] == 768, 'DN role parent')
    require(b['shared'] == b['conflict'] == b['withdrawn'] and b['shared']['correct'] == 384
            and b['independent'] == b['corrected'] and b['corrected']['correct'] == 454
            and (b['false_lineage']['wrong'], b['false_lineage']['unsupported']) == (112, 94)
            and all(v['ambiguous_answered'] == 0 and v['unsupported'] <= v['wrong']
                    for v in b.values()), 'DN bindings')


def check_reference(data):
    record, table, t = data['record'], data['table'], data['technical']
    require(record['depth'] == len(record['mlps']) == 4 and table['rows'] == 5040
            and table['bytes'] == 520*table['rows'] and table['payload_read'] == 80*table['rows']
            and record['front_bytes']+table['bytes']+sum(m['bytes'] for m in record['mlps'])
            == 1145460246, 'DP detached inventory')
    stages = {'embedding', 'block2.ple'} | {f'block{i}.{name}' for i in range(1, 5)
              for name in 'mixed branch residual mlp inject moe output readout'.split()}
    maxima = []
    for key in ('primary', 'long', 'prefix_fp32', 'prefix_fp64'):
        case = t[key]
        errors = case['errors']
        require(set(errors) == stages and all(type(x) is float and isfinite(x) and 0 <= x < 1e-4
                for x in errors.values()) and case['max_error'] == max(errors.values())
                and case['failures'] == case['routing_mismatches'] == [], 'DP errors '+key)
        maxima.append(case['max_error'])
    require(t['strict_relative_limit'] == 1e-4 and t['max_error'] == max(maxima)
            and t['accepted'] is True, 'DP acceptance')
    for name, tokens in [('primary', [65, 66]), ('long', [65, 66, 67]*2)]:
        row = t[name]
        routes = row['top8_fp32']
        require(row['tokens'] == tokens and routes == row['top8_fp64'] and len(routes) == 4
                and all(len(block) == len(tokens) for block in routes)
                and all(len(ids) == len(set(ids)) == 8 and all(map(natural, ids))
                        for block in routes for ids in block), 'DP top-8 '+name)
    require([b[:2] for b in t['long']['top8_fp32']] == t['primary']['top8_fp32'], 'DP prefix')


def check_score(row, positive, total):
    require(set(row) == {'right', 'wrong', 'absent', 'false', 'cost'} and all(map(natural, row.values())),
            'DO invalid score')
    require(row['right']+row['wrong']+row['absent'] == positive and row['false'] <= total-positive,
            'DO positive/unsafe partition')
    # A mistaken positive decision loses the event and incurs a false proposal.
    require(row['cost'] == row['absent']+5*row['wrong']+4*row['false'], 'DO cost')


def check_host(data, gaps):
    require(all(data[k] == gaps[k] for k in ('reader', 'context', 'raw', 'stable', 'retained')),
            'DO parent or retention')
    require(data['index'] == 'f31151783707910a1593a01f09df4b5d49e5ca9592152a39a7b5b9beb0b4e5ce'
            and len(data['queries']) == len({q for q, _ in data['queries']}) == 8
            and all(type(y) is bool for _, y in data['queries']) and data['protected'] == 866,
            'DO teaching')
    packed = json.dumps(dict(schema='vw-do-1', patterns=data['patterns']),
                        separators=(',', ':')).encode()
    require(sha256(packed).hexdigest() == data['chosen'], 'DO veto')
    groups = data['groups']
    require(set(groups) == {'dm', 'dq', 'hard'} and data['paths'] == 8+64+8, 'DO inventory')
    for name, pairs, forms, positives in [('dm', 16, 24, 12), ('dq', 12, 16, 8), ('hard', 16, 6, 4)]:
        group = groups[name]
        rows, positive = 2*pairs*forms, 2*pairs*positives
        arms = group['arms']
        require(set(arms) == set('original none local lesson raw stable chosen full'.split())
                and group['rows'] == rows and group['queries'] == 4*rows
                and group['invocations'] == 4*rows*data['paths'] and group['published'] == 0,
                'DO host coverage '+name)
        for key, arm in arms.items():
            e, h, paths = arm['events'], arm['host'], arm['paths']
            check_score(e, positive, rows)
            check_score(h, 4*positive, 4*rows)
            calls = paths.get('word', 0)+paths.get('unresolved', 0)
            require(sum(paths.values()) == rows and all(map(natural, paths.values()))
                    and calls == arm['calls'] and arm['host_calls'] == 4*calls
                    and calls == (rows if name == 'hard' and key in ('raw', 'stable') else 0),
                    'DO routing '+name+'/'+key)
            for field, size, limit, count in [('bad_pairs', pairs, 2*forms, e['false']+e['wrong']),
                    ('bad_forms', forms, 2*pairs, e['false']+e['wrong']),
                    ('missed_forms', positives, 2*pairs, e['absent'])]:
                hist = arm[field]
                require(sum(hist.values()) == count and all(k in set(map(str, range(size)))
                        and natural(v) and 0 < v <= limit for k, v in hist.items()), 'DO '+field)
            require(sum(arm['bad_kinds'].values()) == e['false']+e['wrong']
                    and arm['bad_kinds'].get('event', 0) == e['wrong']
                    and 0 <= arm['false_polar'] <= h['false']+h['wrong'], 'DO error classes')
        for field in ('events', 'host'):
            require(group['decline'][field] == arms['none'][field]
                    and arms['none'][field]['absent'] == (positive if field == 'events' else 4*positive),
                    'DO abstention')
        samples, drops = group['random_costs'], group['withdraw_costs']
        require(len(samples) == 64 and len(drops) == 8 and all(len(v) == 2 and all(map(natural, v))
                for v in samples+drops), 'DO controls')
        mean = sum(v[0] for v in samples)/64
        chosen, local = arms['chosen'], arms['local']
        require(mean == group['random_mean'] and group['event_accept'] is
                (chosen['events']['cost'] < min(local['events']['cost'], mean)), 'DO event gate')
        # A veto on a single text cannot add a correct answer to the local reader.
        require(chosen['host']['right'] <= local['host']['right'] and group['host_accept'] is False
                and chosen['benefit']['local'] is False, 'DO host gate')
    for key in ('raw', 'stable'):
        require(data['calls'][key] == sum(g['arms'][key]['calls']+g['arms'][key]['host_calls']
                for g in groups.values()), 'DO total callbacks')
    for key in ('none', 'local'):
        require(groups['dm']['arms'][key]['events_pin'] == gaps['arms'][key]['digest'], 'DM replay')
    require(Counter(v[0] for v in groups['dq']['random_costs']) == {96: 14, 192: 28, 216: 17, 240: 5},
            'DQ sampling')


def check_histogram(hist, bins, limit, total):
    require(set(hist) <= set(map(str, range(bins))) and sum(hist.values()) == total
            and all(natural(v) and 0 < v <= limit for v in hist.values()), 'invalid grouped counts')


def check_contrast(data, host):
    require(data['parent'] == host['index'] and data['retained'] == host['retained']
            and data['index'] == 'd11a33a718deba31085b689d5256f2491f4cd40bae1bcf7a1ed3a97808e3d23e'
            and data['questions'] == [8, 1, 4, 5, 13, 22, 16, 23] and data['solo'] == ['the *']
            and data['bytes'] == [693, 41, 205] and len(set(data['files'])) == 3, 'DR teaching')
    groups = data['groups']
    require(set(groups) == {'dm', 'dq', 'hard', 'dr'}, 'DR groups')
    calls = Counter()
    for name, g in groups.items():
        paired = name == 'dr'
        arms, samples, drops = g['arms'], g['random'], g['withdrawals']
        rows = g['rows']
        require(set(arms) == set('local prior none solo reject lesson raw stable chosen full'.split())
                and set(samples) == {f'random{i}' for i in range(64)}
                and set(drops) == {f'drop{i}' for i in range(8)}
                and g['published'] == 0 and g['invocations'] == rows*4*(len(arms)+len(drops)),
                'DR coverage '+name)
        if paired:
            require(rows == 2*8*12*2, 'DR inventory')
            positive = rows//2
        else:
            old = host['groups'][name]
            require((rows, g['inventory']) == (old['rows'], old['inventory']), 'DR inventory '+name)
            positive = old['decline']['events']['absent']
            for key, parent in [('local', 'local'), ('none', 'none'), ('prior', 'chosen')]:
                a, b = arms[key], old['arms'][parent]
                require(a['event_pin'] == b['events_pin'] and all(a[k] == b[k] for k in
                        ('events', 'host', 'host_pin', 'paths')), 'DR parent replay '+name)
        for key, arm in arms.items():
            e, h, paths = arm['events'], arm['host'], arm['paths']
            check_score(e, positive, rows)
            check_score(h, 4*positive, 4*rows)
            count = paths.get('word', 0)+paths.get('unresolved', 0)
            require(sum(paths.values()) == rows and all(map(natural, paths.values()))
                    and count == arm['calls'] and arm['host_calls'] == 4*count
                    and 0 <= arm['false_polar'] <= h['false']+h['wrong'], 'DR routing')
            if key in ('raw', 'stable'):
                calls[key] += 5*count
                require(arm['helps'] is False, 'DR supplement')
            else:
                require(count == 0, 'DR unexpected supplement')
            local = arms['local']['events']
            require(max(0, local['right']-e['right']) <= arm['lost'] <= local['right']
                    and max(0, e['false']+e['wrong']-local['false']-local['wrong'])
                    <= arm['new_errors'] <= e['false']+e['wrong'], 'DR changed decisions')
            if paired:
                n = arm['complete']
                require(e['right']-e['false'] <= n <= min(e['right'], positive-e['false']),
                        'DR complete pairs')
                check_histogram(arm['complete_forms'], 8, 24, n)
                check_histogram(arm['complete_words'], 12, 16, n)
                check_histogram(arm['bad_forms'], 8, 48, e['false']+e['wrong'])
                check_histogram(arm['missed_forms'], 8, 24, e['absent'])
            else:
                require(arm['complete'] is None, 'DR unexpected pair count')
        for table, width in [(samples, 2), (drops, 3)]:
            for v in table.values():
                require(len(v) == width and all(map(natural, v[:-1])) and
                        (natural(v[-1]) and v[-1] <= positive if paired else v[-1] is None),
                        'DR control results')
        avg = sum(v[0] for v in samples.values())/64
        child, base = arms['chosen'], arms['local']
        gain = (child['complete'] > base['complete'] and
                child['events']['cost'] < min(avg, base['events']['cost'])) if paired else None
        require(avg == g['mean'] and g['improves'] is gain, 'DR comparison')
    child = groups['dr']['arms']['chosen']
    require(data['calls'] == dict(calls) and child['lost'] == 48 and child['new_errors'] == 0
            and child['host_better'] is False and data['accepted'] is False, 'DR exchange gate')


def check_confirm(data, contrast):
    arms = data['arms']
    controls = set('single conflict shared removed swapped other reversed repeat'.split())
    paths = {'left', 'right', 'union', 'agree'}
    require(data['parent'] == contrast['index'] and data['events'] == 10*12*2
            and set(arms) == set('local prior chosen full raw stable'.split()) and data['published'] == 0
            and data['invocations'] == 4*data['events']*(len(arms)*len(paths)+len(controls)+1),
            'DS host coverage')
    decline = dict(right=0, wrong=0, false=0, absent=480, cost=480)
    require(data['decline'] == decline, 'DS abstention')
    empty = dict(**decline, complete=0, calls=0, bad_forms={}, false_polar=0,
                 pin=sha256(repr([None]*960).encode()).hexdigest())
    chosen = arms['chosen']
    require(all(chosen[key] == empty for key in controls) and chosen['restored'] == chosen['agree'],
            'DS provenance and restoration')
    calls = {}
    for key, arm in arms.items():
        for path in paths:
            row = arm[path]
            check_score({k: row[k] for k in decline}, 480, 960)
            check_histogram(row['bad_forms'], 12, 80, row['false']+row['wrong'])
            require(natural(row['complete']) and 4*row['complete'] <= row['right'] <= 360+row['complete']
                    and 0 <= row['false_polar'] <= row['false']+row['wrong']
                    and natural(row['calls']), 'DS conclusions')
        union, agree = arm['union'], arm['agree']
        # Requiring agreement can only remove conclusions from the union.
        require(arm['lost'] == union['right']-agree['right'] and arm['new_errors'] == 0
                and arm['improves'] is (arm['lost'] == 0 and agree['cost'] < union['cost']),
                'DS agreement gate '+key)
        if key in ('raw', 'stable'):
            calls[key] = sum(arm[p]['calls'] for p in paths)
            require(agree['calls'] == union['calls'] == arm['left']['calls']+arm['right']['calls']
                    and agree['right'] < chosen['agree']['right'] and arm['helps'] is False,
                    'DS supplement')
        else:
            require(all(arm[p]['calls'] == 0 for p in paths), 'DS unexpected supplement')
    require(calls == data['calls'] and chosen['agree']['right'] > arms['local']['agree']['right']
            and chosen['agree']['wrong'] == chosen['agree']['false'] == 0
            and data['improves_over_local'] is True and data['accepted'] is
            (chosen['improves'] and chosen['agree']['cost'] < decline['cost']), 'DS acceptance')
    require(data['stress'] == {'pairs': 20, 'false': {'agree': 20, 'shared': 0}, 'published': 0},
            'DS common-mode failure')


def check_parents(folder, reports):
    """Where the earlier archive accompanies this one, compare actual parent results."""
    def prior(name):
        return parse((folder/(name+'.json')).read_bytes())

    gaps, lineage, ref = (reports[k] for k in ('gaps', 'lineage', 'reference'))
    context, curriculum, invariant = prior('context'), prior('curriculum'), prior('invariant')
    require(gaps['reader'] == context['receiver'] == curriculum['pins']['chosen']
            and gaps['raw'] == context['word'] == prior('preference')['pin']
            and gaps['context'] == context['pin'] and gaps['stable'] == prior('cancel')['pin'],
            'DM detached parents')
    for key, old in [('parent', 'base'), ('unguarded', 'false0'), ('corrected', 'one'),
                     ('withdrawn', 'only1'), ('both', 'chosen')]:
        require(lineage['roles']['results'][key] ==
                dict(curriculum['roles'][old], pin=curriculum['pins'][old]), 'DN role replay '+key)
    b = lineage['bindings']['results']
    require(b['false_lineage'] == invariant['both_wrong'] and b['shared'] == invariant['results']['empty']
            and b['independent'] == invariant['results']['native'], 'DN binding replay')
    fourth = prior('fourth')
    require(all(ref[k] == fourth[k] for k in ('record', 'table')), 'DP package parent')
    for key, old in [('primary', 'primary'), ('long', 'extended')]:
        require(ref['technical'][key]['top8_fp32'][3] == fourth['technical'][old]['top8'],
                'DP previous fourth block')


def check_remedy(d, dr, ds):
    require(d['parent'] == dr['index'] and d['parent_pins'] == dr['files'] and d['bytes'] == 49
            and d['published'] == 0 and d['retained'] == 23088, 'DT base or retention')
    require(set(d['groups']) == {'dm', 'dq', 'hard', 'dr', 'dt'}, 'DT groups')
    for key, group in d['groups'].items():
        require(set(group) == set('parent corrected reversed withdrawn bag'.split())
                and group['withdrawn'] == group['parent'] == group['bag'], 'DT controls')
        if key != 'dt':
            old = dr['groups'][key]['arms']['chosen']
            require(old['event_pin'] == group['parent']['pin']
                    and old['events'] == group['parent']['events'], 'DT earlier decisions')
            if key == 'dr':
                require(old['host_pin'] == group['parent']['host_pin'], 'DT host baseline')
        size = dict(dm=768, dq=384, hard=192, dr=384, dt=256)[key]
        positive = size//2 if key != 'hard' else 128
        for arm in group.values():
            check_score(arm['events'], positive, size)
            if key in ('dt', 'dr'):
                check_score(arm['host'], 4*positive, 4*size)
                n = arm['complete']
                e = arm['events']
                require(e['right']-e['false'] <= n <= min(e['right'], positive-e['false']),
                        'DT paired counts')
                check_histogram(arm['forms'], 8, size//16, n)
                check_histogram(arm['words'], size//32, 16, n)
                check_histogram(arm['false_forms'], 8, size//8, e['wrong']+e['false'])
        require(not group['corrected']['lost'] and not group['corrected']['new_errors'],
                'DT adverse change')
    pairs = d['paired']
    require(pairs['parent'] == pairs['withdrawn'] == pairs['bag']
            and pairs['parent']['stress'] == ds['stress']
            and all(dict(a['scores'], calls=0) == ds['arms']['chosen']['agree'] for a in pairs.values())
            and pairs['corrected']['stress'] ==
            dict(pairs=20, false=dict(agree=0, shared=0), published=0), 'DT paired controls')
    test = d['groups']['dt']
    old, candidate = test['parent'], test['corrected']
    require((old['complete'], candidate['complete']) == (16, 32)
            and candidate['forms'] == {'0': 16, '4': 16}
            and candidate['false_forms'] == {'2': 16, '5': 16}
            and test['reversed']['lost'] == 16 and d['preserved'] is True
            and d['accepted'] is all(candidate[k]['cost'] < old[k]['cost'] for k in ('events', 'host'))
            and d['solved'] is False, 'DT limited transfer')


def verify(root):
    index = parse((root/'index.json').read_bytes())
    require(set(index) == {k+'.json' for k in NAMES}, 'incomplete index')
    reports = {}
    for key in NAMES:
        name = key+'.json'
        meta = index[name]
        source = f"https://github.com/Griggelor/VibeWeights/actions/runs/{meta['run']}/job/{meta['job']}"
        require(all(natural(meta[k]) and meta[k] for k in ('run', 'job')) and meta['source'] == source
                and re.fullmatch('[a-f0-9]{40}', meta['commit']) and type(meta['metrics']) is list,
                'invalid source '+name)
        raw = (root/name).read_bytes()
        require(sha256(raw).hexdigest() == meta['replay'], 'digest mismatch '+name)
        reports[key] = parse(raw)
    check_gaps(reports['gaps'])
    check_lineage(reports['lineage'], reports['gaps'])
    check_reference(reports['reference'])
    check_host(reports['host'], reports['gaps'])
    check_contrast(reports['contrast'], reports['host'])
    check_confirm(reports['confirm'], reports['contrast'])
    check_remedy(reports['remedy'], reports['contrast'], reports['confirm'])
    if (root.parent/'matching11df').is_dir():
        check_parents(root.parent/'matching11df', reports)
    for name, pin in REPLAY.items():
        require(index[name+'.json']['replay'] == pin, 'changed recorded replay '+name)
    return len(reports)


if __name__ == '__main__':
    print(verify(Path(__file__).parent), 'reports verified')
