"""Offline checks for archived selection experiments, standard library only.

Run beside the sibling roles11du archive. Recorded hashes cover details
unavailable in aggregate counts. This cannot authenticate a remote job or
independently repeat model training and byte comparisons.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re


REPLAY = {
    'coverage.json': '19a5543ba03549de61d62f7346015c25df4ec6c00b95a366a8ae45fdf1de91f7',
    'confirmed.json': '07b3325210b46cfed5ebf688b803d80c1ccda6a93e660151a5b5e93e23fc9571',
    'mutual.json': 'd53257f3ccec3425ae0ebe9fc1d5b7b17b8ff30603e08e24b28722c24de667f9',
    'aliases.json': '77b1364d6311cb7ba695da87448b7cf7c64e1c435b8949d6b54583363dfda6ba',
    'restart.json': '09b6e7c4c688463048236d8f579711161120f7eab9de89cc9ae89ccef3dc23f3',
    'phrases.json': '2bb97dba328960bee2fa420ee528a2bb71b1c1815309d1cca7a2a33f5badcc2e',
    'selection.json': '512f299e1cd393c8fa9ea7c08e535560b0b51f35e4e219bcc19d5de8534d2ae5',
    'intake.json': 'a4a9e526e046874b2bd679ba006c29b781acaa05b61719b4e6546aa12ddc35fc',
    'observed.json': '872a2926cbf001afd7bc107ca9cf916d868632f37454b812dd5cad565ed51ebb',
    'value.json': '55a693853dae47914aafae832a74606b6254ca16dc6e9c6f70e67ad1256bc48d',
    'recovery.json': '8eaedde1e03b544ff8102ca9f0ef8302db59ae9aba423c630c8c85d8a938f49e',
}
PRIOR = {
    'parallel.json': 'c6ca6ba1e6c506c38dbace6efc8aa605dcacde29be18f578d8f86f894b06eac0',
    'paired.json': '6f7f364b00637e42a711f9da416284c8b1fefdf40abe14d11ea853eb1cbbdf41',
    'choice.json': '94684cd43357f19ee422f1b9d7b3611e0edcf976ad64bf23edb23b96aaf3683f',
}
CONTROLS = {'fixed', 'random', 'expected', 'uncertainty'}
POLICIES = CONTROLS | {'value'}
ARMS = POLICIES | {'no_anchor', 'no_block', 'no_penalty'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(path):
    def unique(items):
        data = dict(items)
        require(len(data) == len(items), 'duplicate key in ' + path.name)
        return data

    require(path.is_file() and not path.is_symlink(), 'expected regular file ' + path.name)
    raw = path.read_bytes()
    obj = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    json.dumps(obj, allow_nan=False)
    require(type(obj) is dict and obj, 'invalid report ' + path.name)
    return obj, sha256(raw).hexdigest()


def natural(x):
    return type(x) is int and x >= 0


def pin(x):
    return type(x) is str and re.fullmatch('[a-f0-9]{64}', x) is not None


def counts(row, keys):
    result = [row[k] for k in keys.split()]
    require(all(map(natural, result)), 'invalid counts ' + keys)
    return result


def events(row, size):
    right, absent, false, wrong, cost = counts(row, 'right absent false wrong cost')
    require(right + absent + wrong == size and cost == absent + 5*wrong + 4*false,
            'event coverage or cost')


def delta(old, new):
    pairs = list(zip(old, new, strict=True))
    return dict(lost=sum(a == '+' and b != '+' for a, b in pairs),
                new=sum(a != 'x' and b == 'x' for a, b in pairs),
                fixed=sum(a == 'x' and b != 'x' for a, b in pairs),
                gained=sum(a != '+' and b == '+' for a, b in pairs))


def check_selection(d, prior):
    arms, labels = d['arms'], d['labels']
    require(d['schema'] == 'vw-eb-1' and d['dz'] == prior['pin'] and pin(d['pin'])
            and pin(d['inventory']) and d['excluded'] == []
            and counts(d, 'texts invocations published') == [32, 32*144*7, 0]
            and set(arms) == {'learned', 'small', 'always', 'reverse', 'ea2', 'ea3', 'dz'}
            and labels == [True, False]*16 and all(type(x) is bool for x in labels), 'EB inventory')
    cases = list(zip(labels, d['scores'], d['routes'], strict=True))
    used = {'single', 'double'}
    require(all(type(s) in (float, int) and r in used | {'missing', 'direct'}
                and (r not in used or s > .15) for _, s, r in cases), 'EB route')
    require(counts(d, 'use false_use gate_wrong unsure') ==
            [sum(r in used for _, _, r in cases), sum(r in used and not y for y, _, r in cases),
             sum(abs(s) > .15 and (s > 0) != y for y, s, _ in cases),
             sum(abs(s) <= .15 for _, s, _ in cases)], 'EB gate decisions')
    old, main = arms['ea3'], arms['learned']
    for name, row in arms.items():
        text = row['outcomes']
        require(len(text) == 32 and set(text) <= set('+-x') and pin(row['pin']), 'EB decisions')
        good, skip, bad = (text.count(c) for c in '+-x')
        require(counts(row, 'correct skipped wrong cost complete') ==
                [good, skip, bad, skip + 5*bad, sum(text[i:i+2] == '++' for i in range(0, 32, 2))]
                and row['references'] == Counter(text[::2]) and row['incidental'] == Counter(text[1::2]),
                'EB pair scores')
        changes = delta(old['outcomes'], text)
        require(all(row[k] == changes[k] for k in ('lost', 'new')), 'EB change counts')
        host = row['host']
        events(host, 48*32)
        require(host['right'] == 48*good and host['false'] + host['wrong'] == 48*bad
                and host['cost'] == 48*row['cost'], 'EB host expansion')
        if name in ('ea2', 'ea3', 'dz'):
            require(sum(row['routes'].values()) == 32, 'EB routes')
    require(Counter(arms['dz']['paths']) == arms['dz']['routes']
            and d['gate_benefit'] == delta(arms['always']['outcomes'], main['outcomes']),
            'EB routing comparison')
    previous = {k: v['strict'] for k, v in prior['checks'].items()}
    previous.update(ea2=prior['new']['arms']['ea3']['outcomes'],
                    control=prior['incidental']['arms']['ea3']['outcomes'])
    require(set(previous) == set(d['retained']), 'EB prior inventory')
    for key, row in d['retained'].items():
        require(row['before'] == previous[key] and len(row['small']) == len(previous[key])
                and set(row['after'] + row['small']) <= set('+-x')
                and all(row[k] == n for k, n in delta(row['before'], row['after']).items()),
                'EB retained ' + key)
    improves = (main['complete'] > old['complete'] and main['cost'] < min(32, old['cost'])
                and all(not (x['lost'] or x['new']) for x in [main, *d['retained'].values()]))
    require(d['improves'] is improves, 'EB acceptance')


def check_intake(d, selection):
    retained = selection['retained']
    names = {'incidental': 'ea_control', 'control': 'ea2_control'}
    require(d['schema'] == 'vw-ec-1' and d['pin'] == selection['dz']
            and set(d['named']) == {names.get(k, k) for k in retained}, 'EC inventory')
    for key, old in retained.items():
        row = d['named'][names.get(key, key)]
        text, scale = old['before'], 72 if key in ('du', 'dw') else 12
        n = len(text)*scale
        routes, score = row['routes'], row['score']
        events(score, n)
        require(row['reports'] == n and pin(row['pin']) and score['right'] == scale*text.count('+')
                and score['wrong'] + score['false'] == scale*text.count('x')
                and sum(routes.values()) == 3*n and routes['named'] == scale*(len(text)-text.count('-'))
                and routes['other'] == 2*routes['named'], 'EC prior decisions ' + key)
    anon, host = d['anonymous'], d['ea2_host']
    require(anon['events'] == d['named']['du']['score'] and anon['complete'] == anon['events']['right']
            and host['calls'] == 12*d['named']['ea2']['reports']
            and host['score'] == {k: 4*v for k, v in d['named']['ea2']['score'].items()},
            'EC anonymous and host')
    c = d['contrasts']
    require(c['checked'] == 120 and c['routes'] == dict(anonymous=12, named=24, operator=24, invalid=60)
            and c['previous_mismatches'] == dict(absent=12, attribute=12, missing_fourth=12,
                                                 unknown_first=12), 'EC contrasts')


def check_observed(d, prior):
    arms = d['arms']
    good = {'restored', 'resumed', 'corrected', 'restart_active'}
    false = {'false_pair_only', 'false_sensor_too'}
    empty = set('common_false different_verb extra_action intervening other other_incident '
                'overlap_a overlap_b removed restart_withdrawn reversed shared withdrawn '
                'wrong_direction wrong_verb'.split())
    require(set(arms) == good | false | empty | {'pair', 'observed'} and d['published'] == 0
            and d['reader'] == 'context/context' and pin(d['inventory'])
            and d['invocations'] == 3*sum(r['cases'] for r in arms.values()), 'EE inventory')
    source = prior['arms'][d['reader']]
    require(arms['pair'] == arms['observed']
            and all(arms['pair'][k] == source[k] for k in source if k in arms['pair']),
            'EE prior pair')
    common = source['controls']['common_false']
    for key, row in arms.items():
        n = 864 if key in ('pair', 'observed') else 12
        active = source['complete'] if n == 864 else source['controls']['restored']['active'] if key in good else 0
        errors = common['false_confirmations'] if key in false else 0
        require(counts(row, 'cases correct complete missed errors false_confirmations false_pair '
                       'wrong_direction_or_class') == [n, active, active, n-active, errors, errors, errors, 0]
                and pin(row['pin']), 'EE decisions ' + key)
        if key in good:
            require(row == arms['restored'], 'EE correction or restart')
        elif key in empty:
            require(row == arms['withdrawn'], 'EE withdrawal or suppression')
        elif key in false:
            require(all(row[k] == v for k, v in common['against_truth'].items()), 'EE shared error')


def check_value(d, prior):
    require(d['schema'] == 'vw-ed-1' and d['budget'] == [6, 12] and pin(d['trace'])
            and counts(d, 'offers seeds blocked restored') == [48, 32, 13, 2*32*len(ARMS)]
            and set(d['actions']) == ARMS and set(d['results']) == {'first', 'second', 'fresh'},
            'ED inventory')
    for p, action in d['actions'].items():
        checked, blocked, queries = counts(action, 'checked blocked blocked_queries')
        require(checked == 32*sum(range(6, 18)) and blocked <= checked and queries <= 32*12
                and counts(action, 'changed lost gained delta_cost') == [0]*4, 'ED anchors')
        require(counts(action, 'fault_changed_order fault_changed_set') ==
                [0 if p in ('fixed', 'random') else 32]*2 and
                counts(action, 'different_order different_set') == [0 if p in ('value', 'no_anchor')
                                                                    else 32]*2, 'ED path changes')
    for label, split in d['results'].items():
        n, blocked = {'first': (12, 2), 'second': (12, 0), 'fresh': (24, 7)}[label]
        arms, costs = split['arms'], split['clean_costs']
        require(counts(split, 'forms blocked') == [n, blocked]
                and set(arms) == set(costs) == set(split['paired']) == ARMS, 'ED split')
        for p, stages in arms.items():
            require(set(stages) == {'clean', 'false', 'corrected', 'withdrawn'}, 'ED stages')
            for row in stages.values():
                ok, skip, bad, cost = counts(row, 'correct skipped wrong cost')
                require(ok + skip + bad == 32*n and skip >= 32*blocked
                        and cost == skip + 5*bad, 'ED outcomes')
            values = costs[p]
            require(len(values) == 32 and all(natural(v) and blocked <= v <= 5*n-4*blocked for v in values)
                    and sum(values) == stages['clean']['cost'], 'ED clean costs')
            diff = [u-v for u, v in zip(costs['value'], values, strict=True)]
            require(split['paired'][p] == [sum(x < 0 for x in diff), diff.count(0),
                                            sum(x > 0 for x in diff)], 'ED paired comparison')
            if p in CONTROLS and label != 'fresh':
                previous = prior['results'][label]['arms'][p]
                require(previous['clean'] == stages['clean']
                        and values == [x[0] for x in previous['per_seed']], 'ED DV baseline')
            if p in ('fixed', 'random'):
                require(stages['clean'] == stages['corrected'], 'ED fixed plan correction')
                if label != 'fresh':
                    require(stages['withdrawn'] == previous['withdrawn'], 'ED DV withdrawal')
        require(costs['no_anchor'] == costs['value']
                and arms['no_anchor']['clean'] == arms['value']['clean'], 'ED anchor ablation')
        main = arms['value']['clean']
        improves = all(main['cost'] < arms[p]['clean']['cost']
                       and main['wrong'] <= arms[p]['clean']['wrong'] for p in CONTROLS)
        require(split['improves'] is improves, 'ED split acceptance')
    require(d['primary'] is d['results']['fresh']['improves']
            and d['improves'] is all(r['improves'] for r in d['results'].values()), 'ED acceptance')


def check_recovery(d, value):
    require(d['schema'] == 'vw-ed2-1' and d['budget'] == value['budget']
            and d['seeds'] == list(range(32)) and set(d['arms']) == POLICIES
            and counts(d, 'forms corrected_position verified') == [24, 7, 32*len(POLICIES)],
            'ED2 inventory')
    split = value['results']['fresh']
    for p, row in d['arms'].items():
        need, delta_cost = row['extra'], row['corrected_delta']
        require(len(need) == len(delta_cost) == 32 and all(natural(x) and x <= 11 for x in need)
                and sum(need) == row['total']
                and row['histogram'] == Counter(map(str, need))
                and row['completed'] == {str(b): sum(x <= b for x in need) for b in (0, 1, 2, 4, 8, 11)}
                and need.count(0) == 32-value['actions'][p]['fault_changed_set'], 'ED2 budget')
        for stage in ('clean', 'corrected'):
            old = split['arms'][p][stage]
            require(counts(row, stage+'_cost '+stage+'_wrong') == counts(old, 'cost wrong'),
                    'ED2 prior '+stage)
        require(all(type(x) is int and 7 <= c+x <= 92 and (n > 0 or x == 0)
                    for x, c, n in zip(delta_cost, split['clean_costs'][p], need, strict=True))
                and sum(delta_cost) == row['corrected_cost']-row['clean_cost']
                and counts(row, 'better equal worse') == [sum(x < 0 for x in delta_cost),
                                                          delta_cost.count(0),
                                                          sum(x > 0 for x in delta_cost)],
                'ED2 correction outcomes')


def check_phrases(d, eb):
    require(d['schema'] == 'vw-eb2-1' and d['published'] == 0 and d['improves'] is True
            and d['labels'] == [True, False]*12 and not d['excluded']
            and d['pin'] == eb['pin'] and d['dz'] == eb['dz'], 'phrase inventory')
    require(d['development']['inventory'] == eb['inventory']
            and d['development']['arms']['eb']['pin'] == eb['arms']['learned']['pin'],
            'development baseline')
    require(set(d['retained']) == set(eb['retained']), 'missing retention check')
    for key, row in d['retained'].items():
        require(row['before'] == row['after'] == eb['retained'][key]['after'],
                'phrase retention')
    for key, n, expected in [('new', 24, (7, 8)), ('development', 32, (12, 15))]:
        record = d[key]
        require(counts(record, 'texts invocations') == [n, n*288], 'phrase coverage')
        before, after = [record['arms'][a] for a in ('eb', 'phrases')]
        for row, good in zip([before, after], expected, strict=True):
            text = row['outcomes']
            require(len(text) == len(row['paths']) == n and set(text) <= set('+-x')
                    and row['complete'] == good == sum(text[i:i+2] == '++' for i in range(0, n, 2))
                    and counts(row, 'correct skipped wrong') == [text.count(c) for c in '+-x']
                    and row['cost'] == text.count('-') + 5*text.count('x'), 'phrase scores')
            events(row['host'], n*48)
            require(row['host']['cost'] == row['cost']*48
                    and row['host']['right'] == row['correct']*48, 'phrase host')
        for x, y, a, b in zip(before['outcomes'], after['outcomes'],
                              before['paths'], after['paths'], strict=True):
            require((x == y and a == b or a == 'missing' and b.startswith('refined_'))
                    and (x != '+' or y == '+') and (x == 'x' or y != 'x'), 'invalid retry')
        require(after['cost'] < before['cost'], 'no improvement')


def check_restart(d, old):
    require(d['schema'] == 'vw-ed3-1' and d['seeds'] == list(range(32))
            and set(d['arms']) == POLICIES and counts(d, 'verified pause') == [160, 2]
            and pin(d['archive']), 'invalid restart trial')
    paid, more, pending = 0, 0, 0
    for name, row in d['arms'].items():
        extra = old['arms'][name]['extra']
        require(row['before'] == [min(2, n) for n in extra]
                and row['after'] == [max(n-2, 0) for n in extra]
                and row['paused'] == sum(n > 2 for n in extra), 'restart budget drift')
        paid += sum(row['before'])
        more += sum(row['after'])
        pending += row['paused']
    require(counts(d, 'before after paused') == [paid, more, pending] == [191, 405, 95],
            'restart accounting')


def check_lexical(row, host):
    correct, wrong, absent, false, cost = counts(row, 'correct wrong absent false cost')
    p, n = (96, 48) if host else (552, 3312)
    require(correct+wrong+absent == p and false <= n
            and cost == (5*wrong+absent)*n+4*false*p, 'weighted lexical cost')
    if host:
        s = row['events']
        require(len(s) == p+n and set(s[:p]) <= set('+-x') and set(s[p:]) <= set('!o')
                and pin(row['pin']) and [s.count(c) for c in '+x-!'] == [correct, wrong, absent, false],
                'lexical host decisions')
        if 'host' in row:
            events(row['host'], 4*p)
            require(row['host']['right'] == 4*correct and row['queries'] == 12*(p+n)
                    and row['host']['cost'] == 4*(5*wrong+absent+4*false), 'host accounting')


def check_trace(trace):
    require(trace['depth'] == 1 and trace['prefix'] == 'The' and trace['pooling'] == 'suffix-mean'
            and trace['calls'] == len(trace['pieces']) == 60 and min(trace['pieces']) >= 1
            and trace['tokens'] == 60+sum(trace['pieces'])
            and trace['macs'] == trace['routed_macs'] > 0
            and all(pin(trace[k]) for k in ('front', 'mlp', 'words', 'inputs', 'outputs'))
            and trace['inputs'] != trace['outputs'], 'missing or inconsistent donor work')


def check_aliases(d, selection):
    check_trace(d['trace'])
    require(d['schema'] == 'vw-ef-1' and d['published'] == 0 and d['donor_removed'] is True
            and d['student'] == selection['pin'] and set(d['pins']) == {
                'inputs', 'block', 'spelling', 'shifted', 'random'}
            and all(map(pin, d['pins'].values()))
            and set(d['arms']) == set(d['pins']) | {'plain', 'oracle'}, 'EF controls')
    for key, arm in d['arms'].items():
        check_lexical(arm['test'], True)
        if key == 'plain':
            continue
        w = arm['words']
        check_lexical(w, False)
        require(len(w['ranks']) == 24 and 1 <= min(w['ranks']) <= max(w['ranks']) <= 24
                and w['ranks'].count(1) == w['top'] and w['forced']+w['tied'] <= 552
                and len(w['by_unknown']) == 12 and sum(w['by_unknown']) == w['false']
                and arm['parameters'] == 864 and arm['bytes'] == 1554, 'lexical inventory')
    a = d['arms']
    require(a['oracle']['test']['cost'] == a['oracle']['words']['cost'] == 0
            and a['inputs']['test']['cost'] == 96*48 < a['block']['test']['cost']
            and not d['inputs_gain'] and not d['block_gain'], 'EF decision')


def check_mutual(d, prior):
    controls = set(prior['pins'])
    require(d['schema'] == 'vw-ef2-1' and d['published'] == 0 and d['donor_removed'] is True
            and set(d['arms']) == controls | {'both'}, 'EF2 contacts')
    receipts = d['receipt']
    require(receipts['first']['pins'] == prior['pins'] and receipts['first']['trace'] == prior['trace']
            and receipts['second']['trace']['words'] != prior['trace']['words'], 'EF2 source')
    for index, key in enumerate(('first', 'second')):
        receipt = receipts[key]
        check_trace(receipt['trace'])
        require(set(receipt['saved']) == set(d['arms']) and set(receipt['pins']) == controls
                and all(map(pin, receipt['saved'].values())), 'missing unit')
        for n in ('block', 'inputs'):
            for test in ('words', 'test'):
                row = receipt['dense'][n][test]
                check_lexical(row, test == 'test')
                if key == 'first':
                    require(all(v == prior['arms'][n][test][k] for k, v in row.items()),
                            'changed dense projection')
        for arm in d['arms'].values():
            require(arm['restored'] is True and arm['retained'] is True and pin(arm['replay']),
                    'failed isolation')
            check_lexical(arm[key]['test'], True)
            w = arm[key]['words']
            check_lexical(w, False)
            require(w['correct'] % 23 == w['false'] % 23 == 0
                    and (w['correct']+w['false'])//23+w['wrong'] == arm['links'][index],
                    'link accounting')
    trial = {k: v['second'] for k, v in d['arms'].items()}
    refs = [trial[k] for k in ('spelling', 'random', 'shifted')]
    refs.append(receipts['second']['dense']['inputs'])
    for k in ('inputs', 'block', 'both'):
        alternatives = refs if k == 'inputs' else refs+[trial['inputs']]
        passed = all(trial[k][a]['cost'] < min([limit]+[r[a]['cost'] for r in alternatives])
                     for a, limit in [('words', 552*3312), ('test', 96*48)])
        if k != 'inputs':
            passed &= all(trial[k][a][m] <= trial['inputs'][a][m]
                          for a in ('words', 'test') for m in ('false', 'wrong'))
        require(d[k+'_gain'] == passed, 'EF2 decision')


def check_confirmation(d, prior):
    check_trace(d['trace'])
    require(d['schema'] == 'vw-ef3-1' and d['published'] == 0 and d['donor_removed'] is True
            and d['trace']['words'] not in {v['trace']['words'] for v in prior['receipt'].values()}
            and set(d['arms']) == set(prior['arms']) and d['budget'] == 8,
            'EF3 third vocabulary')
    require(len(d['direct']) == 64 and all(natural(x) and x <= 8 for x in d['direct']),
            'direct teacher')
    arms = d['arms']
    for name, row in arms.items():
        check_lexical(row['words'], False)
        check_lexical(row['unverified'], False)
        check_lexical(row['test'], True)
        u = row['unverified']
        require(row['asks'] == 8 and u['correct']+u['wrong']*23+u['false'] == 23*8
                and row['approved']*23 == row['words']['correct'] == u['correct']
                and row['test']['correct'] == row['approved']*4
                and all(row[k]['false'] == row[k]['wrong'] == 0 for k in ('words', 'test')),
                'approval coverage '+name)
        prices = row['costs']
        require(len(prices) == 9 and prices[0] == 552*3312 and prices[-1] == row['words']['cost']
                and len(row['without']) == 8 and pin(row['pin']), 'cost curve')
        for i, without in enumerate(row['without']):
            require(prices[i]-prices[i+1] == without-prices[-1]
                    and without-prices[-1] in (0, 23*3312), 'paired benefit')
    for key in ('inputs', 'block', 'both'):
        refs = ['spelling', 'random', 'shifted'] + ([] if key == 'inputs' else ['inputs'])
        passes = all(arms[key]['approved'] > arms[k]['approved']
                     and all(arms[key][t]['cost'] < arms[k][t]['cost'] for t in ('words', 'test'))
                     for k in refs)
        require(d[key+'_gain'] == passes, 'EF3 decision')
    edit = d['edit']
    for kind in ('restored', 'altered'):
        check_lexical(edit[kind]['words'], False)
        check_lexical(edit[kind]['test'], True)
    require(edit['pin'] == arms['inputs']['pin'] and edit['kind'] == 'rejected'
            and all(edit['restored'][k] == arms['inputs'][k] for k in ('words', 'test'))
            and edit['altered']['words']['false'] == 23 and edit['altered']['test'] == edit['restored']['test'],
            'EF3 targeted revision')


def check_coverage(d):
    require(d['schema'] == 'vw-ef4-1' and d['published'] == 0 and d['synthetic'] is True,
            'EF4 provenance')
    for key, pairs, observed in [('fixed', 36, [24, 24, 24]),
                                 ('cover', 24*23+12*12, [24, 24*23, 12*24])]:
        row = d[key]
        require(row['probe_pairs'] == pairs and row['invocations'] == 24*sum(observed)
                and pin(row['pin']), 'host coverage')
        for k, n, hit in zip(('good', 'wrong', 'unsupported'), (24, 552, 288), observed, strict=True):
            require(row['ledger'][k] == n and row['ledger'][k+'_observed'] == hit
                    and row['ledger'].get(k+'_missed', 0) == n-hit, 'single-link visibility')


def verify(root):
    root = Path(root)
    index, _ = parse(root/'index.json')
    names = {path.name for path in root.glob('*.json')} - {'index.json'}
    require(set(REPLAY) <= names == set(index), 'incomplete or unindexed evidence')
    reports, prior = {}, {}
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
    for name, expected in PRIOR.items():
        prior[name], digest = parse(root.parent/'roles11du'/name)
        require(digest == expected, 'changed earlier evidence '+name)
    check_selection(reports['selection.json'], prior['parallel.json'])
    check_intake(reports['intake.json'], reports['selection.json'])
    check_observed(reports['observed.json'], prior['paired.json'])
    check_value(reports['value.json'], prior['choice.json'])
    check_recovery(reports['recovery.json'], reports['value.json'])
    check_phrases(reports['phrases.json'], reports['selection.json'])
    check_restart(reports['restart.json'], reports['recovery.json'])
    check_aliases(reports['aliases.json'], reports['selection.json'])
    check_mutual(reports['mutual.json'], reports['aliases.json'])
    check_confirmation(reports['confirmed.json'], reports['mutual.json'])
    check_coverage(reports['coverage.json'])
    for name, digest in REPLAY.items():
        require(index[name]['replay'] == digest, 'changed recorded replay '+name)
    for name in sorted(names-set(REPLAY)):
        print(name, 'manifest and JSON structure only')
    return len(reports)


if __name__ == '__main__':
    try:
        print(verify(Path(__file__).parent), 'reports verified')
    except (OSError, KeyError, TypeError, ValueError, RecursionError) as error:
        raise SystemExit(f'Invalid archive: {error}') from error
