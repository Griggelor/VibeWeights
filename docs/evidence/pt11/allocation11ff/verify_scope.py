"""Independent checks for the fixed FH/FI panels. No experiment imports."""
from collections import Counter
from copy import deepcopy
from re import fullmatch


def _check(condition, label):
    if not condition:
        raise ValueError(label)


def _digest(value):
    _check(type(value) is str and fullmatch('[a-f0-9]{64}', value), 'invalid fingerprint')
    return value


def _counts(obj):
    if isinstance(obj, dict):
        for part in obj.values():
            _counts(part)
    elif isinstance(obj, list):
        for part in obj:
            _counts(part)
    elif type(obj) is not str and obj is not None:
        _check(type(obj) is int and obj >= 0, 'expected nonnegative integer')


def _language(fh):
    _counts(fh)
    _check(fh['schema'] == 'vw-fh-1' and fh['seeds'] == list(range(288, 296))
           and fh['branches'] == 8 and fh['budget'] == 24, 'FH design')
    _check(_digest(fh['choices']) != _digest(fh['replay']), 'FH replay')
    policies = ('observed', 'mixed', 'free', 'random')
    arms = {c+'/'+p for c in ('alias', 'independent') for p in policies}
    scores, costs, starts = (fh[k] for k in ('scores', 'costs', 'order_right_by_seed'))
    _check(set(scores) == set(costs) == set(starts) == arms, 'FH arms')
    runs = 8*8
    for arm in sorted(arms):
        channel, policy = arm.split('/')
        c, s, series = costs[arm], scores[arm], starts[arm]
        independent = channel == 'independent'
        _check(c['responses'] == runs*24 and c['receipt_bytes'] > c['responses']
               and c['recombined'] == dict(observed=0, free=0, mixed=3*runs, random=193)[policy],
               arm+' budget')
        # 25 word pairs, two contexts. 12 pairs were reported, six queried.
        order = s['order']
        hits = order.get('right', 0)
        _check(len(series) == 8 and sum(series) == hits and max(series) <= 8*6*2
               and order == s['canonical'] and order.get('wrong', 0) == 0
               and order['abstained'] == 25*runs and order['lost'] + hits == 25*runs,
               arm+' transfer')
        for left, right, count in (('observed', 'unseen', 12*2*runs),
                                   ('asked', 'unasked', 6*2*runs),
                                   ('opposite', 'stable', 832*2)):
            _check(Counter(s[left])+Counter(s[right]) == Counter(order)
                   and sum(s[left].values()) == count, arm+' split '+left)
        _check(s['unasked'].get('right', 0) == 0 and s['observed']['abstained'] == 749
               and s['opposite']['abstained'] == 832, arm+' role partition')
        for key, part in [('history_heavy', 'observed'), ('novelty_heavy', 'unseen')]:
            _check(Counter(s[key]) == Counter(order)+Counter(s[part])+Counter(s[part]),
                   arm+' weights')
        _check(s['paths'] == ({'deferred': 3200-hits, 'reordered': hits} if hits
                              else {'deferred': 3200})
               and s['withdrawn'] == dict(abstained=1600, lost=1600)
               and s['previous'] == dict(abstained=1088, lost=192, right=576, wrong=128)
               and s['new_action'] == s['new_subject'] == dict(abstained=runs, lost=runs)
               and s['both_new'] == dict(right=runs, wrong=runs), arm+' retention')
        for alt in ('names', 'legacy'):
            row = s[alt]
            _check(row.get('right', 0)+row['lost'] == 1600
                   and row.get('wrong', 0)+row['abstained'] == 1600, arm+' '+alt)
        if independent:
            _check(s['names'] == order and s['asked']['lost'] <= c['conflicts'] <= 2*6*runs
                   and (c['recombined'] or not s['unseen'].get('right')), arm+' witnesses')
        else:
            _check(not hits and not c['conflicts'] and s['legacy'] == order
                   and s['names']['wrong'] > 0, arm+' common origin')
        if policy == 'free':
            _check(all(table[arm] == table[channel+'/observed'] for table in (scores, costs, starts)),
                   arm+' free baseline')
    mixed, observed = 'independent/mixed', 'independent/observed'
    wins = sum(m > o for m, o in zip(starts[mixed], starts[observed], strict=True))
    _check(wins == 3 and sum(starts[mixed])-sum(starts[observed]) == -16
           and scores[mixed]['unseen']['right'] == 131
           and scores[mixed]['novelty_heavy']['right'] > scores[observed]['novelty_heavy']['right'],
           'FH paired result')


def _scope(fi):
    _check(fi['head'] == '07e7bcf08131b2f0b5a4a3bb6c29d3268fb5b64413f75aab9d9838641d8eaf88',
           'FI head')
    histories, trials = fi['histories'], fi['trials']
    _counts(histories)
    _check(len(histories) == 3 and len(trials) == 2, 'FI design')
    active = histories[0]['active']
    _check(len(active) == 2 and sorted(set(map(_digest, active))) == active, 'FI members')
    fingerprints = set(active)
    db = work = 0
    for n, h in zip((0, 4, 16), histories, strict=True):
        # Four initial events, three select/admit pairs, one withdrawal.
        _check(h['corrections'] == n and h['revision'] == 11+2*n and h['decisions'] == 2
               and h['active'] == active and h['active_bytes'] == 1941
               and h['db'] > db and h['work'] > work and 0 < h['payload'] < h['db'],
               'FI constant portfolio')
        db, work = h['db'], h['work']
        r = h['restart']
        _check(r['missing'] == ['erz', 'schmelztiegel']
               and r['results'] == [[None, 'review'], [None, 'review'], ['assistant', 'alias'],
                                   [None, 'open_scope'], [None, 'open_scope'], [None, 'conflict']],
               'FI restart answers')
        fingerprints.update(map(_digest, (r['stamp'], r['tip'])))
    for reverse, t in zip((False, True), trials, strict=True):
        _counts({k: v for k, v in t.items() if k != 'reverse'})
        size = 2*4*2
        _check(t['reverse'] is reverse and t['previous_conflicts'] == size
               and t['charges'] == 2 and t['controls'] == 8, 'FI trial')
        for name, lost in [('ex', 0), ('protected', size), ('released', 0)]:
            _check(t['scores'][name] == dict(abstained=lost, calls=size, cleared_lost=lost,
                  cleared_right=size-lost, cleared_wrong=0, open_wrong=size-lost), 'FI '+name)
        new = t['successor']
        _check(new['training'] == new['checks'] == 4 and new['restored'] == new['novel'] == 1
               and new['conflicts'] == new['guarded'] == size//2
               and new['missing'] == ['brennschale'], 'FI partial handover')
        fingerprints.update(map(_digest, (new['member'], new['tip'])))
    _check(len(fingerprints) == 2+3*2+2*2, 'FI reused identity or revision')


def verify(fh, fi):
    """Check semantic invariants. File hashes belong to the enclosing manifest."""
    try:
        _language(fh)
        _scope(fi)
    except (KeyError, AttributeError, IndexError, TypeError) as exc:
        raise ValueError('malformed FH/FI report') from exc


def faults(fh, fi):
    """Each edit must fail on its own. Leave both supplied reports untouched."""
    verify(fh, fi)
    edits = (
        (0, ('costs', 'alias/mixed', 'responses'), 1535),
        (0, ('scores', 'independent/mixed', 'history_heavy', 'right'), 600),
        (0, ('scores', 'independent/random', 'paths', 'reordered'), 315),
        (0, ('scores', 'alias/random', 'names', 'wrong'), 0),
        (0, ('scores', 'alias/observed', 'withdrawn', 'lost'), 1599),
        (0, ('order_right_by_seed', 'independent/mixed', 0), 40),
        (1, ('histories', 1, 'active', 0), '0'*64),
        (1, ('histories', 2, 'revision'), 42),
        (1, ('histories', 0, 'restart', 'results', 3, 0), 'assistant'),
        (1, ('trials', 0, 'scores', 'protected', 'cleared_lost'), 0),
        (1, ('trials', 1, 'scores', 'released', 'cleared_wrong'), False),
        (1, ('trials', 1, 'successor', 'missing'), []),
    )
    for index, path, value in edits:
        reports = deepcopy((fh, fi))
        node = reports[index]
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        try:
            verify(*reports)
        except ValueError:
            continue
        raise ValueError(f'undetected FH/FI fault at {path}')
    return len(edits)
