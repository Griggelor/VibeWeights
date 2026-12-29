"""Unabhängige Prüfung der veröffentlichten PT11FJ-Berichte ohne Lerncode."""
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
import re


FIXED = ('none', 'once', 'local', 'reverse', 'constant')
TRIALS = FIXED[2:] + tuple(f'split{i:02}' for i in range(16))
LOCAL = FIXED[:2] + TRIALS
EXTRA = ('subset', 'permuted', 'uniform', 'full', 'shuffled')
# Sende-, Empfangsbits, Kontakte bei 144 Bit, anfängliche Lücken.
GROUPS = {'ek': (108,34,12,29), 'next': (108,36,12,29),
          'probe': (110,31,11,36), 'fresh': (108,34,12,33)}
LIMITS = {'bits':144, 'calls':12}
R2 = '5b39047f897f55256877fd3b2c8127516fe4d198'


def _check(condition, reason):
    if not condition:
        raise ValueError('PT11FJ: '+reason)


def _wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _same(actual, expected, reason):
    # JSON unterscheidet auch True, 1 und 1.0.
    _check(_wire(actual) == _wire(expected), reason)


def _pin(value):
    _check(type(value) is str and re.fullmatch('[0-9a-f]{64}', value), 'ungültige Kennung')


def _reads(reads):
    _check(set(reads) == {'part','full'}, 'fehlende Auslese')
    for trace in reads.values():
        for key in ('words','inputs'):
            _pin(trace[key])
        for key in ('rows','calls','tokens','bytes_read','hashed_bytes','tokenizer_bytes','verified_bytes'):
            _check(type(trace[key]) is int and trace[key] > 0, 'ungültiger Lesezähler')
        _check(trace['revision'] == R2 and trace['prefix'] == 'The'
               and trace['pooling'] == 'suffix-mean', 'falscher Spender')
        _check(trace['hashed_bytes'] == 2584136912 and trace['tokenizer_bytes'] == 4827458
               and trace['verified_bytes'] == trace['hashed_bytes'] + trace['tokenizer_bytes'],
               'falsche Prüfgröße')
        _check(trace['tokens'] >= 2*trace['calls'] and trace['rows'] <= trace['tokens']-trace['calls']
               and trace['bytes_read'] == trace['rows']*(512*4 + 64*2), 'falsche Nutzbytes')
    for key in ('calls','tokens','rows','bytes_read'):
        _check(reads['part'][key] < reads['full'][key], 'keine echte Teilmenge')


def _arm(row, base, tail, gaps):
    for k in ('path','model','pin'):
        _pin(row[k])
    for k in ('right','wrong','missing','false','abstained','old_missed','cost',
              'gained','lost','positions','replaced'):
        _check(type(row[k]) is int and row[k] >= 0, 'ungültiger Zähler '+k)
    _check(row['right']+row['missing']+row['wrong'] == 36
           and row['false']+row['abstained'] == 15 and row['old_missed'] <= 9,
           'unvollständige Prüfung')
    _check(row['cost'] == row['missing'] + 5*row['wrong'] + 4*row['false'], 'falsche EK-Kosten')
    _check(row['lost'] <= base['right'] and row['gained'] <= 36-base['right']
           and row['right'] == base['right']-row['lost']+row['gained'], 'falsche Trefferbilanz')
    _check(type(row['estimate']) is float and isfinite(row['estimate'])
           and 0 <= row['estimate'] <= gaps, 'ungültige Prognose')
    _check(0 <= row['replaced'] <= row['positions'] <= tail
           and bool(row['positions']) == (row['path'] != base['path']), 'unmögliche Fragefolge')
    different = row['pin'] != base['pin']
    _check(not different or row['model'] != base['model'], 'Antwortwechsel bei gleichem Modell')
    _check(row['replaced'] or row['model'] == base['model'], 'Modellwechsel bei gleicher Wortmenge')
    _check(different or not (row['gained'] or row['lost']), 'Trefferwechsel bei gleichen Antworten')
    safe = not (row['wrong'] or row['false'] or row['old_missed'])
    effective = row['positions'] >= 2 and row['replaced'] > 0 and different
    _check(row['effective'] is effective, 'falsche Wirksamkeit')
    _check(row['safe_gain'] is (effective and safe and row['cost'] < base['cost']),
           'falscher sicherer Gewinn')
    _check(safe, 'veröffentlichte Fehlerfreiheit verletzt')


def _comparison(arms):
    concordant = discordant = ties = 0
    for a,b in combinations((arms[k] for k in TRIALS), 2):
        if a['estimate'] == b['estimate'] or a['cost'] == b['cost']:
            ties += 1
        elif (a['estimate'] > b['estimate']) == (a['cost'] < b['cost']):
            concordant += 1
        else:
            discordant += 1
    winner = sorted(TRIALS, key=lambda k: -arms[k]['estimate'])[0]
    return dict(concordant=concordant, discordant=discordant, tied=ties, choice=winner,
                chosen_cost=arms[winner]['cost'], safe_gains=sum(arms[k]['safe_gain'] for k in TRIALS),
                changed=sum(arms[k]['effective'] for k in TRIALS))


def _verify(local, native):
    _check(type(local) is dict and type(native) is dict, 'zwei Berichte erforderlich')
    for report, active in ((local, False), (native, True)):
        _check(report['schema'] == 'vw-fj-1' and report['native_read'] is active,
               'falscher Lauf')
        _same(report['published'], 0, 'unzulässige Veröffentlichung')
        _same(report['limits'], LIMITS, 'falsche Grenzen')
        _check(set(report['panels']) == set(GROUPS), 'fehlende Gruppe')
    comparisons, passed = [], []
    for group, (sent, received, calls, gaps) in GROUPS.items():
        before, after = local['panels'][group], native['panels'][group]
        _check('reads' not in before, 'lokale Auslese')
        _reads(after['reads'])
        for panel in (before,after):
            for key in ('plan','exam','forecast'):
                _pin(panel[key])
            _check(set(panel['budgets']) == set(LIMITS), 'fehlende Grenze')
            if group != 'probe':
                _same(panel['budgets']['bits'], panel['budgets']['calls'], 'gleiche Tarife, andere Wege')
        for key in ('plan','exam'):
            _check(before[key] == after[key], 'abweichende Grundlage')
        for budget in LIMITS:
            old, new = before['budgets'][budget], after['budgets'][budget]
            s,r,c = (120,34,12) if (group,budget) == ('probe','calls') else (sent,received,calls)
            for view in (old,new):
                for key in ('price','forecast_price'):
                    _same(view[key], dict(sent=s, received=r, calls=c, bits=s+r), 'ungleicher Tarif')
            arms = new['arms']
            _check(set(arms) == set(LOCAL+EXTRA), 'unvollständige native Arme')
            _same(old['arms'], {k:arms[k] for k in LOCAL}, 'abweichende lokale Kontrolle')
            for row in arms.values():
                _arm(row, arms['none'], c-4, gaps)
            result = _comparison(arms)
            for view in (old,new):
                _same(view['comparison'], result, 'abweichendes Paarurteil')
            candidate = arms['subset']
            success = (candidate['safe_gain'] and candidate['cost'] <= arms['full']['cost']
                       and candidate['cost'] < min(arms[k]['cost'] for k in
                           (*FIXED, result['choice'], 'permuted', 'uniform')))
            _check(new['passes'] is success, 'falsches Gruppenergebnis')
            if budget == 'bits':
                comparisons.append(result)
                passed.append(success)
    balance = [c['concordant']-c['discordant'] for c in comparisons]
    gate = (sum(c['safe_gains'] > 0 for c in comparisons) >= 2
            and sum(v > 0 for v in balance) >= 2 and sum(balance) > 0)
    _check(gate and local['native_eligible'] is True and native['native_eligible'] is True,
           'unzulässige native Auslese')
    _check(native['passes'] is all(passed), 'falsches Gesamtergebnis')
    _check(native['local_sha256'] == sha256(_wire(local)+b'\n').hexdigest(), 'falscher Vorablauf')


def verify(local, native):
    """Prüft die öffentliche Bilanz. Die EL-Dateien selbst liegen hier nicht vor."""
    try:
        _verify(local, native)
    except (KeyError, TypeError, IndexError, AttributeError, OverflowError) as error:
        raise ValueError('PT11FJ: ungültige Berichtsstruktur') from error


def faults(local, native):
    """Jeder Eingriff betrifft eine frische Kopie. Rückgabe ist die Zahl erkannter Fehler."""
    verify(local, native)
    cases = (
        ('local.native_eligible', False),
        ('native.local_sha256', '0'*64),
        ('native.passes', True),
        ('native.panels.probe.reads.part.bytes_read', 1),
        ('native.panels.probe.reads.full.revision', 'unbekannt'),
        ('native.panels.probe.budgets.calls.forecast_price.bits', 144),
        ('native.panels.probe.budgets.bits.comparison.tied', 0),
        ('native.panels.probe.budgets.bits.arms.local.path', '0'*64),
        ('native.panels.probe.budgets.bits.arms.subset.cost', 0),
        ('native.panels.probe.budgets.bits.arms.subset.gained', 0),
        ('native.panels.probe.budgets.bits.arms.subset.effective', False),
        ('native.panels.probe.budgets.bits.arms.subset.safe_gain', True),
        ('native.panels.probe.budgets.bits.arms.subset.false', False),
        ('native.panels.probe.budgets.bits.arms.subset.estimate', float('nan')),
        ('native.panels.probe.budgets.bits.arms.full', None),
        ('native.panels.probe.budgets.bits.passes', True),
    )
    for path, replacement in cases:
        copies = deepcopy(dict(local=local, native=native))
        target = copies
        *parents, field = path.split('.')
        for key in parents:
            target = target[key]
        target[field] = replacement
        try:
            verify(**copies)
        except ValueError:
            continue
        raise ValueError('PT11FJ: Gegenprobe nicht erkannt '+path)
    return len(cases)
