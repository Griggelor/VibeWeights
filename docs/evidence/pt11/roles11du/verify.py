"""Offline consistency checks for the archived DU–EA3 reports, using only Python.

The core replay hashes also cover details not derivable from aggregate
counts. Metadata checks cannot authenticate a remote job or rerun a model.
Additional reports without a dedicated validator get JSON and manifest checks.
"""
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import random
import re


REPLAY = {
    'contrast.json': 'bfec36b0f2ecbc10049cdb1c2917f61c4f97f2c0c79fefa1fc152f7c24a4d89a',
    'attributes.json': '9482dc3b80dcfdc3878d2b0627ca7860c3a151617b719bfcf28ac5f2ac68b52c',
    'parallel.json': 'c6ca6ba1e6c506c38dbace6efc8aa605dcacde29be18f578d8f86f894b06eac0',
    'roles.json': '904f3e69ee2b8a12070857d1ba8668000f4f48d5786389193cc7b81d6dc5a6d1',
    'paired.json': '6f7f364b00637e42a711f9da416284c8b1fefdf40abe14d11ea853eb1cbbdf41',
    'choice.json': '94684cd43357f19ee422f1b9d7b3611e0edcf976ad64bf23edb23b96aaf3683f',
    'native.json': '834e6b15353bddb7c1f942da15287478fa0a2eb56135972c8ecea6e1a4ca5427',
    'verified.json': 'c4d3ade963ac83d33f61c8c788da63c8cbeff3b3ed59218cd4cc5c23f8ff3e69',
}
RELAY_PIN = '62e1eb772a4683c50e1f0d7ae0c6def55386784ec162ef70b8fd1eb0b7e8c024'
SPLITS = {'first', 'second'}
LOCAL = {'local', 'local_input', 'local_shifted', 'local_random', 'local_r2'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(path):
    def unique(items):
        data = dict(items)
        require(len(data) == len(items), 'duplicate key in '+path.name)
        return data

    require(path.is_file() and not path.is_symlink(), 'expected regular file '+path.name)
    raw = path.read_bytes()
    obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    json.dumps(obj, allow_nan=False)
    require(type(obj) is dict and obj, 'expected nonempty JSON object '+path.name)
    return obj, sha256(raw).hexdigest()


def natural(x):
    return type(x) is int and x >= 0


def pin(x):
    return type(x) is str and re.fullmatch('[a-f0-9]{64}', x) is not None


def counts(row, keys):
    result = [row[k] for k in keys.split()]
    require(all(map(natural, result)), 'invalid counts '+keys)
    return result


def events(row, size):
    right, absent, false, wrong, cost = counts(row, 'right absent false wrong cost')
    require(right+absent+wrong == size and cost == absent+5*wrong+4*false,
            'DU eligible events or cost')
    return wrong+false


def check_roles(d):
    require(counts(d, 'reports invocations published') == [864, 864*3*4*6, 0]
            and d['removed'] == [] and d['decline'] == dict(events=864, host=3456), 'DU inventory')
    arms, pins = d['arms'], d['pins']
    require(set(pins) == {'context', 'position', 'sequence', 'inverted'}
            and all(map(pin, pins.values())) and set(arms) == set(pins) | {'dr', 'dt'}, 'DU arms')
    base, chosen = arms['dt'], arms['context']
    for name, arm in arms.items():
        total = arm['complete']
        for field in ('forms', 'pairs'):
            partition = arm[field]
            require(set(partition) <= set(map(str, range(12)))
                    and all(natural(v) and v <= 72 for v in partition.values())
                    and sum(partition.values()) == total, 'DU '+field)
        for key, changes, size in [('events', 'event_changes', 864), ('host', 'host_changes', 3456)]:
            old, now = base[key], arm[key]
            lost, gained, fixed, new = counts(arm[changes], 'lost gained fixed new')
            require(now['right'] == old['right']-lost+gained
                    and events(now, size) == events(old, size)-fixed+new
                    and lost <= old['right'] and fixed <= events(old, size), 'DU transitions')
        require(arm['host'] == {k: 4*v for k, v in arm['events'].items()}
                and total <= arm['events']['right'], 'DU host expansion')
        if name in pins:
            routes = arm['routes']
            e = arm['events']
            require(set(routes) <= {'operator', 'other', 'selected', 'uncertain'}
                    and sum(routes.values()) == 3*864 and total == e['right']
                    and routes['selected'] == e['right']+e['wrong']+e['false']
                    and routes['other'] == 2*routes['selected'], 'DU exclusive selection')
    require(set(d['titles']) == {'context', 'dt'}, 'DU substitutions')
    for arm in d['titles'].values():
        events(arm['events'], 864)
        require(0 <= arm['complete'] <= arm['events']['right'], 'DU substituted cases')
    previous = d['previous']
    controls = previous['controls']
    sizes = dict(dm=(768, 384), dq=(384, 192), dr=(384, 192), dt=(256, 128), hard=(192, 128))
    require(set(controls) == set(sizes), 'DU historical sets')
    for key, (n, expected) in sizes.items():
        row = controls[key]
        require(sum(row['routes'].values()) == n, 'DU historical routes')
        for side in ('earlier', 'current'):
            events(row[side], expected)
        if key != 'dt':
            require(row['routes'] == {'parent': n} and row['earlier'] == row['current'],
                    'DU parent path')
    paired, stress = previous['paired'], previous['stress']
    events(paired, 480)
    require(paired['right'] == 4*paired['complete'] and stress['published'] == 0
            and stress['pairs'] == 20 and set(stress['false']) == {'agree', 'shared'}, 'DU prior DS')
    kept = (previous['retained'] == 23088 and not any(v['lost'] or v['new'] for v in controls.values())
            and paired['pin'] == 'aba318fc7b169dc2811d85ade3c860bc41800166025991e53b12cfacf8c700a7'
            and not any(stress['false'].values()))
    improves = (chosen['complete'] > base['complete'] and all(
        chosen[k]['cost'] < min(base[k]['cost'], d['decline'][k]) for k in ('events', 'host')))
    exchange = improves and kept and all(not chosen[k]['lost'] and not chosen[k]['new']
                                        for k in ('event_changes', 'host_changes'))
    require(previous['preserved'] is kept and d['improves'] is improves
            and d['exchange'] is exchange, 'DU acceptance')


def check_paired(d, roles):
    readers = ('context', 'position')
    require(counts(d, 'templates verbs permutations paired_cases invocations published')
            == [12, 12, 6, 864, 4*3*(864+12*8), 0]
            and set(d['arms']) == {a+'/'+b for a in readers for b in readers}, 'DW inventory')
    for name in readers:
        for i in (0, 1):
            row = d['single'][name+'/'+str(i)]
            require(sum(row.values()) == 864 and set(row) <= {'correct', 'miss', 'wrong'},
                    'DW individual coverage')
        e = roles['arms'][name]['events']
        first = d['single'][name+'/0']
        require(first['correct'] == e['right'] and first.get('wrong', 0) == e['false']+e['wrong'],
                'DW first account vs DU')
    for arm in d['arms'].values():
        by_form = arm['by_form']
        require(len(by_form) == 12, 'DW template count')
        for k in 'complete correct errors false_pair missed wrong_direction_or_class'.split():
            require(sum(row[k] for row in by_form) == arm[k], 'DW subtotal '+k)
        for row in by_form:
            require(row['complete'] == row['correct'] == 72-row['missed']
                    and row['complete'] in (0, 72)
                    and row['errors'] == row['false_pair'] == row['wrong_direction_or_class'] == 0,
                    'DW template outcomes')
        agreement = arm['agreement']
        require(sum(agreement.values()) == 864 and agreement['agree_correct'] == arm['complete']
                and agreement.get('agree_wrong', 0) == 0, 'DW agreement')
        controls = arm['controls']
        require(set(controls) == set('shared removed restored other reversed different_verb '
                                     'extra_action common_false'.split()), 'DW controls')
        for key, row in controls.items():
            # Reversal produced zero in this snapshot. It is not a general safeguard.
            expected = arm['complete']//72 if key in ('restored', 'common_false') else 0
            require(counts(row, 'cases active proposals') == [12, expected, expected],
                    'DW control '+key)
        bad = controls['common_false']
        truth = bad['against_truth']
        require(bad['false_confirmations'] == bad['proposals'] == truth['false_pair'] == truth['errors']
                and truth['missed'] == 12 and truth['correct'] == 0, 'DW shared falsehood')


def score(row, size):
    good, skip, bad, cost = counts(row, 'correct skipped wrong cost')
    require(good+skip+bad == size and cost == skip+5*bad, 'template partition or cost')


def cheaper(a, b):
    return a['cost'] < b['cost'] and a['wrong'] <= b['wrong']


def check_choice(d):
    require(d['schema'] == 'vw-dv-1' and d['budget'] == [6, 12] and set(d['results']) == SPLITS
            and counts(d, 'offers forms seeds heads restored') == [48, 12, 32, 32*5*3, 32*5*2],
            'DV inventory')
    controls = {'fixed', 'random', 'stratified', 'uncertainty'}
    for split in d['results'].values():
        arms = split['arms']
        require(set(arms) == controls | {'expected'} and set(split['paired']) == controls, 'DV arms')
        main = arms['expected']
        for name, arm in arms.items():
            for stage in ('clean', 'false_last', 'withdrawn'):
                score(arm[stage], 384)
            pairs = arm['per_seed']
            require(len(pairs) == 32 and all(natural(c) and natural(w) and 0 <= c-5*w <= 12-w
                                            for c, w in pairs), 'DV seed constraints')
            require(list(map(sum, zip(*pairs))) == counts(arm['clean'], 'cost wrong'), 'DV seed totals')
            if name in controls:
                diff = [u[0]-v[0] for u, v in zip(main['per_seed'], pairs, strict=True)]
                require(split['paired'][name] == [sum(x < 0 for x in diff), diff.count(0),
                                                  sum(x > 0 for x in diff)], 'DV paired wins')
        require(split['improves'] is all(cheaper(main['clean'], arms[k]['clean']) for k in controls),
                'DV split acceptance')
    require(d['improves'] is all(s['improves'] for s in d['results'].values()), 'DV acceptance')


def check_native(d, verified, roles, paired):
    require(d['schema'] == 'vw-dx-1' and set(d['results']) == SPLITS
            and counts(d, 'train per_split shared_templates extra_width') == [48, 12, 0, 4096]
            and d['margin'] == .25 and d['ridge'] == 2 and d['work']['calls'] == 72
            and d['work']['routed_macs'] > 0 and d['features']['input'] != d['features']['r2'],
            'DX native work')
    energy = d['train_energy']
    require(set(energy) == LOCAL | {'r2'} and energy['local'] > 0 and all(
        isclose(v, energy['local']*(1 if k in ('local', 'r2') else 2), abs_tol=2e-10, rel_tol=0)
        for k, v in energy.items()), 'DX feature energy')
    require(d['local'] == roles['pins']['context']
            and d['results']['first']['local']['du_pair_pin'] == roles['arms']['context']['pin'],
            'DX DU baseline')
    require(verified['source'] == REPLAY['native.json'] and verified['student'] == d['student']
            and verified['block_calls'] == 0 and set(verified['results']) == SPLITS, 'DX reload')

    def wins(a, b):
        return a['correct'] > b['correct'] and a['wrong'] <= b['wrong']

    for split, rows in d['results'].items():
        require(set(rows) == LOCAL | {'r2', 'distilled'}, 'DX arms')
        for row in rows.values():
            score(row, 12)
        single = paired['single']['context/'+('0' if split == 'first' else '1')]
        require(72*rows['local']['correct'] == single['correct']
                and 72*rows['local']['wrong'] == single.get('wrong', 0), 'DX DW baseline')
        require(rows['distilled'] == verified['results'][split]
                and d['student'] == d['local'] and rows['distilled']['pin'] == rows['local']['pin'],
                'DX identical student')
    require(d['improves'] is all(wins(row['local_r2'], row[k]) for row in d['results'].values()
                                 for k in (LOCAL-{'local_r2'}) | {'r2'})
            and d['transfer_improves'] is all(wins(row['distilled'], row['local'])
                                              for row in d['results'].values()), 'DX acceptance')


def check_relay(d, native):
    require(d['schema'] == 'vw-dx2-1' and set(d['results']) == SPLITS
            and counts(d, 'labels unlabelled seeds') == [18, 30, 32] and d['work']['calls'] == 48
            and d['work']['routed_macs'] > 0 and all(d[k] == native[k] for k in ('front', 'mlp'))
            and len(d['pins']) == 32 and all(map(pin, d['pins'])), 'DX2 inventory')
    selected = []
    for seed in range(32):
        order = list(range(48))
        random.Random(seed).shuffle(order)
        selected.append(order[:18])
    require(d['selected'] == sha256(repr(selected).encode()).hexdigest(), 'DX2 labelled lessons')
    require(set(d['distinct']) == LOCAL and d['distinct']['local'] == 0
            and all(natural(v) and v <= 32 for v in d['distinct'].values()), 'DX2 changed models')
    for rows in d['results'].values():
        require(set(rows) == LOCAL, 'DX2 arms')
        for row in rows.values():
            score(row, 384)
            costs = row['per_seed']
            require(len(costs) == 32 and all(natural(c) and c <= 60 for c in costs)
                    and sum(costs) == row['cost'] and pin(row['pin']), 'DX2 seed costs')
    require(d['improves'] is all(cheaper(rows['local_r2'], rows[k]) for rows in d['results'].values()
                                 for k in LOCAL-{'local_r2'}), 'DX2 acceptance')


def outcomes(row, values, n, paired):
    score(row, n)
    require(len(values) == n and counts(row, 'correct skipped wrong') ==
            [values.count(c) for c in '+-x'], 'template decisions')
    complete = sum(values[i:i+2] == '++' for i in range(0, n, 2)) if paired else None
    require(row['complete'] == complete, 'complete pairs')


def check_host(report, values):
    n = len(values)
    require(events(report, n*48) == values.count('x')*48
            and report['right'] == values.count('+')*48
            and report['cost'] == (5*values.count('x')+values.count('-'))*48,
            'template to host expansion')


def check_contrast(d, native):
    require(d['schema'] == 'vw-dz-1' and d['published'] == 0 and d['train'] == 48
            and d['base'] == native['local'], 'DZ configuration')
    prior = [native['results'][k]['local']['du_pair_pin'] for k in ('first', 'second')]
    require(d['preserved']['linked'] == d['preserved']['du'] == prior, 'preservation')
    for key, n, excluded in [('dy', 18, [0, 2, 3]), ('dz', 24, [])]:
        study = d['studies'][key]
        require(study['excluded'] == excluded and study['forms'] == n
                and study['reports'] == 12*n and study['invocations'] == n*288,
                'DZ exclusion and checks')
        for k, row in study['arms'].items():
            require(all(len(s) == 2 for s in row['pairs']), 'pair size')
            values = ''.join(row['pairs'])
            outcomes(row, values, n, True)
            if k in ('du', 'linked'):
                check_host(study['host'][k]['totals'], values)
    arms = d['studies']['dz']['arms']
    a, b = arms['linked'], arms['joint']
    require(d['improves'] is (cheaper(a, b) and a['cost'] < 24 and a['complete'] > b['complete']),
            'DZ acceptance')


def check_attributes(d, contrast, original=None):
    later = original is not None
    baseline, candidate = ('ea', 'ea2') if later else ('dz', 'ea')
    require(d['schema'] == ('vw-ea2-1' if later else 'vw-ea-1') and d['published'] == 0
            and d['pin'] == contrast['pins']['linked'], 'EA frozen weights')
    for key, n in [('new', 16 if later else 24), ('incidental', 8 if later else 12)]:
        group = d[key]
        require(group['texts'] == n and group['invocations'] == 144*n*len(group['arms']),
                'EA group size')
        for arm in group['arms'].values():
            values = arm['outcomes']
            outcomes(arm, values, n, key == 'new')
            check_host(arm['host'], values)
            require(sum(arm['routes'].values()) == len(arm['paths']) == n
                    and all(arm['paths'].count(k) == v for k, v in arm['routes'].items()),
                    'EA routing')
            pairs = list(zip(group['arms'][baseline]['outcomes'], values, strict=True))
            require(arm['lost'] == sum(x == '+' and y != '+' for x, y in pairs)
                    and arm['new'] == sum(x != 'x' and y == 'x' for x, y in pairs), 'EA changes')
    checks = d['checks'] if later else {k: d[k] for k in ('du', 'dw', 'dz')}
    for r in checks.values():
        pairs = list(zip(r['prior'], r['current'], strict=True))
        require(r['new'] == sum(x != 'x' and y == 'x' for x, y in pairs)
                and r['lost'] == sum(x == '+' and y != '+' for x, y in pairs)
                and (not later or r['strict'] == r['current']), 'EA retained decisions')
    eligible = [*checks.values(), d['incidental']['arms'][candidate]]
    a, b = [d['new']['arms'][k] for k in (candidate, baseline)]
    require(d['improves'] is (a['complete'] > b['complete'] and cheaper(a, b)
                              and a['cost'] < d['new']['texts']
                              and all(not (q['lost'] or q['new']) for q in eligible)), 'EA acceptance')
    if later:
        repair = d['incidental']['arms']['ea3']
        require(checks['ea']['prior'] == original['new']['arms']['ea']['outcomes']
                and d['repaired'] is (repair['wrong'] < eligible[-1]['wrong'] and not repair['lost']
                                      and d['new']['arms']['ea3']['pin'] == a['pin']), 'EA3 repair')


def verify(root):
    root = Path(root)
    index, _ = parse(root/'index.json')
    names = {p.name for p in root.glob('*.json')} - {'index.json'}
    require(set(REPLAY) <= names == set(index), 'incomplete or unindexed evidence')
    reports = {}
    for name, meta in index.items():
        require(re.fullmatch(r'[A-Za-z0-9_-]+\.json', name) and type(meta) is dict
                and set(meta) == {'commit', 'run', 'job', 'source', 'replay', 'metrics'},
                'invalid manifest entry '+name)
        run, job = counts(meta, 'run job')
        url = f'https://github.com/Griggelor/VibeWeights/actions/runs/{run}/job/{job}'
        require(run and job and meta['source'] == url and re.fullmatch('[a-f0-9]{40}', meta['commit'])
                and type(meta['metrics']) is list and pin(meta['replay']), 'invalid source '+name)
        reports[name], digest = parse(root/name)
        require(meta['replay'] == digest, 'digest mismatch '+name)
    roles, paired, native = (reports[k+'.json'] for k in ('roles', 'paired', 'native'))
    check_roles(roles)
    check_paired(paired, roles)
    check_choice(reports['choice.json'])
    check_native(native, reports['verified.json'], roles, paired)
    check_contrast(reports['contrast.json'], native)
    check_attributes(reports['attributes.json'], reports['contrast.json'])
    check_attributes(reports['parallel.json'], reports['contrast.json'], reports['attributes.json'])
    for k in SPLITS:
        relay = reports['relay.json']['results'][k]['local']
        arm = reports['choice.json']['results'][k]['arms']['random']
        require(relay['per_seed'] == [v[0] for v in arm['per_seed']]
                and all(relay[m] == arm['clean'][m] for m in arm['clean']), 'DX2 DV baseline')
    if 'relay.json' in reports:
        check_relay(reports['relay.json'], native)
        require(index['relay.json']['replay'] == RELAY_PIN, 'changed recorded relay replay')
    for name, digest in REPLAY.items():
        require(index[name]['replay'] == digest, 'changed recorded replay '+name)
    for name in sorted(names-set(REPLAY)-{'relay.json'}):
        print(name, 'manifest and JSON structure only')
    return len(reports)


if __name__ == '__main__':
    try:
        print(verify(Path(__file__).parent), 'reports verified')
    except (OSError, KeyError, TypeError, ValueError, RecursionError) as error:
        raise SystemExit(f'Invalid archive: {error}') from error
