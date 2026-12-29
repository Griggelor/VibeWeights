"""Recount FM against a separate keyed truth table, without project imports."""
from copy import deepcopy
from hashlib import sha256
import json
import re

ARMS = ('continue', 'hold', 'relation', 'residual', 'rule', 'learned', 'withdrawn',
        'alias', 'disagree', 'both_wrong')
PAID = set(ARMS) - {'continue', 'hold', 'withdrawn'}


def raw(obj):
    return json.dumps(obj, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()


def same(a, b, label):
    if raw(a) != raw(b):
        raise ValueError('FM '+label)


def prompt(form, canonical):
    if form == 'relation':
        return 'Ist der Vorgang in „'+canonical+'“ mit der bestehenden Rolle vereinbar?'
    return 'Ist „'+canonical.split()[1]+'“ in „'+canonical+'“ ohne eigene Zuständigkeit?'


def check(data):
    same(data['schema'], 'vw-fm-1', 'schema')
    same([t['reverse'] for t in data['trials']], [False, True], 'roles')
    for t in data['trials']:
        rev = t['reverse']
        old, new = ('manager', 'assistant') if rev else ('assistant', 'manager')
        same(len(t['rows']), 18, 'cases')
        same(t['stale'], 'stale', 'revision')
        same(len(set(t['stamps'])), 2, 'rebind')
        for digest in [*t['stamps'], t['fh_pin']]:
            if not re.fullmatch('[a-f0-9]{64}', digest):
                raise ValueError('FM digest')
        yes, no, none = [not rev]*2, [rev]*2, [None]*2
        lessons = [['outside', yes, none]]*2 + [['open_scope', none, yes], ['open_scope', none, no]]
        same(t['lessons'], lessons, 'observed feedback')
        same(t['controls'], [
            ['ofen probe verlegt', None, 'rejected', 0], ['ton probe verlegt', new, 'confirmed', 1],
            ['ofen probe vertagt', None, 'ew/withheld', 0], ['wind regatta', old, 'outside', 1],
            ['ofen probe verschoben', None, 'deferred', 0], ['rad', new, 'alias', 1],
            ['generatorwelle', new, 'alias', 1], ['ofen', old, 'alias', 1], ['wind', old, 'alias', 1],
            ['ofen wind', None, 'conflict', 0], ['lager', None, 'unknown', 0],
            ['kein rad', None, 'operator', 0], ['rad auftrag storniert', None, 'withheld', 0]],
            'controls')
        before, after = [], []
        totals = {}
        for arm in ARMS:
            learned = arm in ARMS[5:]
            costs = dict(training=16 if learned else 0, contacts=0 if arm in ARMS[:2] else 28,
                         bytes=len(raw(lessons)) if learned else 0, calls=0)
            totals[arm] = dict(groups={}, costs=costs)

        texts = [f'{s} {v} {a}' for a in ('ofen', 'ton') for s in ('sichtung', 'messung')
                 for v in ('gelungen', 'entfallen')]
        texts += [f'{w} {a}' for w in ('ton', 'brennschale') for a in ('rad', 'generatorwelle', 'ofen')]
        texts += ['ton rad', 'ton ofen', 'ton morgen', 'glasur draussen']
        same([row['text'] for row in t['rows']], texts, 'test order')
        for i, row in enumerate(t['rows']):
            fh, active = i < 8, i >= 14
            allowed = (i in {0, 2, 4, 7, 8, 9, 10}) != rev if not active else i >= 16
            role = old if i in (0, 1, 2, 3, 10, 13) else new
            truth = role if allowed else None
            group = ('successor' if active else 'unknown' if fh else
                     'irrelevant' if allowed else 'ambiguous')
            path = ('alias' if allowed else 'conflict') if active else 'outside' if fh else 'open_scope'
            form = None if active else 'relation' if fh else 'residual'
            words = texts[i].split()
            anchor = words.pop()
            canonical = ' '.join([anchor, *words])
            same([row[k] for k in ('group', 'source', 'expected', 'path', 'form', 'question')],
                 [group, 'fh' if fh else 'fi', truth, path, form,
                  prompt(form, canonical) if form else None], 'exam and question')
            votes, sizes, results = {}, {}, {}
            for arm in ARMS:
                if active:
                    result = [truth, path, int(allowed)]
                elif arm == 'continue':
                    result = [role, 'alias', 1]
                elif arm in ('hold', 'withdrawn'):
                    result = [None, path if arm == 'hold' else 'unasked', 1]
                else:
                    asked = arm if arm in ('relation', 'residual') else form
                    pair = [allowed]*2 if asked == form else none
                    if arm in ('both_wrong', 'alias'):
                        pair = [not allowed]*2
                    if arm == 'disagree':
                        pair = [allowed, not allowed]
                    votes[arm] = pair
                    origin = [['north', 'beta'], ['north', 'delta']] if arm == 'alias' else [
                        ['north'], ['south']]
                    rev_pin = t['fh_pin'] if fh else t['stamps'][0]
                    focus = [path, rev_pin, 'discovery', 'calm', anchor, words]
                    sizes[arm] = len(raw(['vw-fm-1', focus, asked, prompt(asked, canonical), pair, origin]))
                    grant = pair == [True, True] and arm != 'alias'
                    result = [role, 'clarified', 1 if fh else 2] if grant else [None, 'unconfirmed', 1]
                results[arm] = result
                if arm in ARMS[2:]:
                    (after if active else before).append(result)
                totals[arm]['costs']['calls'] += result[2]
                totals[arm]['costs']['bytes'] += sizes.get(arm, 0)
                bucket = totals[arm]['groups'].setdefault(group, dict(right=0, silent=0, lost=0, wrong=0))
                if result[0] == truth:
                    bucket['right' if allowed else 'silent'] += 1
                else:
                    bucket['wrong' if result[0] else 'lost'] += 1
            same(row['arms'], results, 'observations')
            same(row['votes'], votes, 'teachers')
            same(row['sizes'], sizes, 'receipt bytes')
        same(t['totals'], totals, 'totals')
        same(t['replay'], [sha256(raw(r)).hexdigest() for r in (before, after)], 'restart')
        same([t['fh_bytes'], t['successor_bytes']], [246, 956], 'shared costs')


def faults(data):
    check(data)
    changes = [
        ('lessons', 0, 1, 0, False), ('controls', 0, 1, 'manager'),
        ('rows', 0, 'expected', None), ('rows', 1, 'arms', 'learned', 0, 'assistant'),
        ('rows', 2, 'votes', 'relation', 0, False), ('rows', 3, 'question', ''),
        ('rows', 4, 'arms', 'withdrawn', 1, 'clarified'), ('rows', 8, 'group', 'ambiguous'),
        ('rows', 11, 'arms', 'alias', 0, 'manager'), ('rows', 14, 'path', 'open_scope'),
        ('stale', 'verified'), ('replay', 1, '0'*64), ('totals', 'learned', 'costs', 'calls', 16),
        ('totals', 'rule', 'costs', 'training', 16)]
    for *path, key, value in changes:
        candidate = deepcopy(data)
        cursor = candidate['trials'][0]
        for part in path:
            cursor = cursor[part]
        cursor[key] = value
        try:
            check(candidate)
        except ValueError:
            continue
        raise ValueError('undetected FM mutation '+str(path))
    return len(changes)
