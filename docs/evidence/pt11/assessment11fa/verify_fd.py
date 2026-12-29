"""Independent checks for the fixed PT11FD archive. File hashes are checked separately."""
from copy import deepcopy
import json
import re


LOCAL = set('active direct uncertain random initial silent confirmed frequent random_word none local'.split())
DONOR = set('full shuffled subset permuted uniform'.split())
LIMITS = {'bits': 144, 'calls': 12}
# Published panel observations, in order:
# prefix (sent, received, failed, unresolved, affected), candidates, actionable,
# full word count, rows (part, full), hits at 144 bits, alternatives with unchanged model.
PANELS = {
    'ek':    ((36, 10, 2, 29, 12), 10, 7, 133, (31, 210), 16, 7),
    'next':  ((36, 12, 2, 29, 19), 15, 9, 139, (35, 234), 11, 12),
    'probe': ((40, 10, 4, 36, 27), 13, 2, 154, (34, 234), 6, 6),
    'fresh': ((36, 10, 3, 33, 18), 25, 10, 157, (50, 225), 13, 13),
}


def require(ok, label):
    if not ok:
        raise ValueError('PT11FD: ' + label)


def packed(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def pin(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value)


def check_reads(info, selected, words, rows):
    traces = info['reads']
    require(set(traces) == {'part', 'full'}, 'read modes')
    for mode, count, n in zip(('part', 'full'), (selected + 3, words), rows, strict=True):
        t = traces[mode]
        require(t['revision'] == '5b39047f897f55256877fd3b2c8127516fe4d198'
                and t['prefix'] == 'The' and t['pooling'] == 'suffix-mean'
                and pin(t['words']) and pin(t['inputs']), 'W8 identity')
        require(t['calls'] == count and t['rows'] == n and t['tokens'] >= count + n
                and t['bytes_read'] == n * (2048 + 2 * 32 * 2)
                and t['hashed_bytes'] == 2584136912 and t['tokenizer_bytes'] == 4827458
                and t['verified_bytes'] == t['hashed_bytes'] + t['tokenizer_bytes'], 'W8 accounting')
    for k in ('words', 'inputs'):
        require(traces['part'][k] != traces['full'][k], 'duplicated read')


def check_arms(arms, panel, budget, hits, sent, received, calls):
    require(set(arms) == LOCAL | DONOR, 'controls')
    for name, a in arms.items():
        label = f'{panel}/{budget}/{name}'
        require(pin(a['pin']) and 1 <= a['models'] <= 16 and a[budget] <= LIMITS[budget]
                and a['bits'] == a['sent'] + a['received'], label + ' budget')
        missing = 36 - a['right'] - a['wrong']
        require(min(missing, a['right'], a['wrong'], a['false'], a['old_missed']) >= 0
                and a['false'] <= 15 and a['old_missed'] <= 9
                and a['low'] <= a['cost'] <= a['high']
                and a['cost'] == missing + 5*a['wrong'] + 4*a['false'], label + ' loss')
        if name not in DONOR | {'local', 'none', 'confirmed'}:
            continue
        require((a['sent'], a['received'], a['calls']) == (sent, received, calls)
                and a['wrong'] == a['false'] == a['old_missed'] == a['sd'] == 0
                and a['low'] == a['high'] and a['models'] == 1, label + ' matched control')
        lost = panel == 'next' and name == 'shuffled'
        require(a['right'] == hits - 2*lost, label + ' hits')
        if name != 'confirmed':
            changed = name != 'none' and (panel, name) not in {('ek','full'), ('probe','shuffled')}
            new_model = lost or (panel == 'fresh' and name in {'local','uniform'})
            require(a['fifth_changed'] == a['transcript_changed'] == 16*changed
                    and a['model_changed'] == 16*new_model, label + ' changed decisions')
    require(arms['subset']['passes'] is False
            and arms['subset']['cost'] == arms['none']['cost'], 'no strict improvement')


def check_ceiling(c, selected, reference, same_model, sent, received, calls):
    bins = {int(k):v for k,v in c['costs'].items()}
    require(pin(c['pin']) and c['reference'] == reference and c['unsafe'] == 0
            and c['calls'] == calls and c['bits'] == sent + received, 'ceiling baseline')
    require(len(bins) == len(c['costs']) and all(0 <= k <= 36 and type(v) is int and v > 0
            for k,v in bins.items()) and sum(bins.values()) == selected == c['alternatives']
            and c['better'] == sum(v for k,v in bins.items() if k < reference)
            and c['same'] == bins.get(reference, 0) and c['same_model'] == same_model <= c['same']
            and c['worse'] == sum(v for k,v in bins.items() if k > reference), 'ceiling histogram')


def verify(local, ceiling, native):
    """Raise ValueError on drift, including when invoked under python -O."""
    try:
        for report in (local, native):
            require(report['schema'] == 'vw-fd-1' and report['limits'] == LIMITS
                    and report['starts'] == 16 and report['passes'] is False
                    and report['published'] == 0, 'header')
        require(ceiling['schema'] == 'vw-fd-ceiling-1' and ceiling['start'] == 0, 'audit header')
        require(all(set(r['panels']) == set(PANELS) for r in (local, ceiling, native)), 'panels')
        projected = deepcopy(native)
        totals = {b:[0,0,0] for b in LIMITS}
        for panel, (prefix, selected, active, words, rows, hits, unchanged) in PANELS.items():
            p = projected['panels'][panel]
            counter = ceiling['panels'][panel]
            info = p['info']
            require(pin(p['exam']) and pin(info['plan']) and set(p['budgets']) == set(counter) == set(LIMITS)
                    and tuple(info[k] for k in ('sent','received','failed','gaps','affected')) == prefix
                    and info['selected'] == selected and info['actionable'] == active, panel + ' plan')
            check_reads(info, selected, words, rows)
            info.update(reads={}, actionable=None)
            for budget, arms in p['budgets'].items():
                extra = int(panel == 'probe' and budget == 'calls')
                calls = 11 if panel == 'probe' and not extra else 12
                sent, received = prefix[0] * calls // 4, prefix[1] + 3*(calls - 4)
                check_arms(arms, panel, budget, hits + extra, sent, received, calls)
                for k in DONOR:
                    del arms[k]
                c = counter[budget]
                check_ceiling(c, selected, arms['none']['cost'], unchanged + extra, sent, received, calls)
                for i, key in enumerate(('better','same','worse')):
                    totals[budget][i] += c[key]
                require(c['better'] == int(panel == 'ek'), 'only ek can improve')
        require(totals == {'bits':[1,42,20], 'calls':[1,41,21]}, 'alternative totals')
        require(packed(projected) == packed(local), 'local replay including all arm pins')
    except (KeyError, TypeError, IndexError, AttributeError, OverflowError) as exc:
        raise ValueError('PT11FD: malformed archive') from exc


def faults(local, ceiling, native):
    """Require the clean archive to pass first. Mutate isolated copies only."""
    verify(local, ceiling, native)
    for index, path, value in (
        (0, 'ek.budgets.bits.local.pin', '0'*64),
        (1, 'fresh.calls.costs.26', 7),
        (1, 'probe.bits.better', 1),
        (2, 'next.info.reads.part.bytes_read', 0),
        (2, 'ek.info.actionable', 11),
        (2, 'probe.budgets.bits.subset.sent', 111),
        (2, 'fresh.budgets.calls.subset.model_changed', 16),
        (2, 'next.budgets.calls.shuffled.cost', 25),
    ):
        reports = [deepcopy(r) for r in (local, ceiling, native)]
        target = reports[index]['panels']
        *keys, field = path.split('.')
        for k in keys:
            target = target[k]
        target[field] = value
        try:
            verify(*reports)
        except ValueError:
            continue
        raise AssertionError('PT11FD accepted mutation: ' + path)
