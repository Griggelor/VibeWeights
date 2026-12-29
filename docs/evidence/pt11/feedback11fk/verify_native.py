"""Re-evaluate the FN2 policy against the matched FJ controls without NumPy."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re


LOCAL = 'd1ef444a471454a775daf13c438e95660847eabeb2c7cf540351a1c1f4a13623'
CHOICES = '4ef4de59100fc25e1ef087b20a20872fc9eb44aa6cc4b21775b5f83aa7b05e5b'
NATIVE = {'subset','uniform','permuted','full','shuffled'}


def require(ok):
    if not ok:
        raise ValueError('inconsistent FN2 record')


def packed(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'


def load(name,pin):
    raw = Path(__file__).with_name(name).read_bytes()
    require(sha256(raw).hexdigest() == pin)
    return json.loads(raw)


def digest(s):
    require(type(s) is str and re.fullmatch('[a-f0-9]{64}',s))


def read_costs(trace,n):
    digest(trace['words'])
    digest(trace['inputs'])
    require(trace['revision'] == '5b39047f897f55256877fd3b2c8127516fe4d198'
            and trace['prefix'] == 'The' and trace['pooling'] == 'suffix-mean'
            and trace['calls'] == n and trace['tokens'] >= 2*n
            and 0 < trace['rows'] <= trace['tokens']-n
            and trace['bytes_read'] == trace['rows']*2176
            and trace['hashed_bytes'] == 2584136912 and trace['tokenizer_bytes'] == 4827458
            and trace['verified_bytes'] == 2588964370)


def verify_local(data):
    require(sha256(packed(data)).hexdigest() == LOCAL)
    choices = data['choices']
    require(sha256(packed(choices)).hexdigest() == CHOICES)
    history = load('value11fn.json',choices['history'])['history']
    require(data['native_read'] is False and data['published'] == 0)
    for name,p in data['panels'].items():
        choice = choices['panels'][name]
        require(choice['active'] is True and choice['plan'] == p['plan'])
        for b,row in p['budgets'].items():
            known = [r['budgets'][b] for r in history]
            x = choice['budgets'][b]
            distances = [sum(abs(a-z) for a,z in zip(k['features'],x['features'],strict=True)) for k in known]
            ids = sorted(range(24),key=distances.__getitem__)[:5]
            gain = sum(known[i]['subset']['right']-known[i]['none']['right'] for i in ids)/5
            require(x['decision'] == dict(action='subset' if gain>0 else 'none',estimate=gain,nearest=ids))
            require(len(row['arms']) == 21 and row['price'] == row['forecast_price']
                    and all(x['forecast'][k] == v for k,v in row['price'].items()))


def arm(a,base,questions):
    for k in ('model','path','pin'):
        digest(a[k])
    for k in ('right','wrong','missing','false','abstained','gained','lost','cost',
              'positions','replaced','old_missed'):
        require(type(a[k]) is int and a[k] >= 0)
    require(a['right']+a['wrong']+a['missing'] == 36 and a['false']+a['abstained'] == 15
            and a['old_missed'] <= 9 and a['gained'] <= 36-base['right'] and a['lost'] <= base['right']
            and a['right']-base['right'] == a['gained']-a['lost']
            and a['cost'] == a['missing']+5*a['wrong']+4*a['false']
            and a['replaced'] <= a['positions'] <= questions
            and (a['positions'] == 0) == (a['path'] == base['path'])
            and 0 <= a['estimate'] <= 36)
    changed = (a['positions'] >= 2 and a['replaced'] > 0 and a['model'] != base['model']
               and a['pin'] != base['pin'])
    clean = not (a['wrong'] or a['false'] or a['old_missed'])
    require(a['effective'] is changed and a['safe_gain'] is (changed and clean and a['cost'] < base['cost']))


def verify(data):
    local = load('local11fn2.json',LOCAL)
    verify_local(local)
    require(data['local_sha256'] == LOCAL and data['native_read'] is True
            and data['schema'] == 'vw-fn2-1' and type(data['published']) is int
            and data['published'] == 0 and packed(data['choices']) == packed(local['choices'])
            and data['panels'].keys() == local['panels'].keys())
    summaries = {}
    for b in ('bits','calls'):
        totals = dict(none=0,subset=0,permuted=0,chosen=0,oracle=0,queries=0,safe=True)
        for name,p in data['panels'].items():
            before = local['panels'][name]
            decision = data['choices']['panels'][name]
            digest(p['forecast'])
            require(p['plan'] == before['plan'] and p['exam'] == before['exam']
                    and set(p['budgets']) == {'bits','calls'} and set(p['reads']) == {'part','full'})
            read_costs(p['reads']['part'],decision['part'])
            read_costs(p['reads']['full'],decision['available'])
            require(p['reads']['part']['rows'] <= p['reads']['full']['rows'])
            row = p['budgets'][b]
            arms = row['arms']
            orig = before['budgets'][b]
            require(set(arms) == set(orig['arms']) | NATIVE)
            require(all(packed(row[k]) == packed(orig[k]) for k in ('price','forecast_price','comparison')))
            require(all(packed(arms[k]) == packed(a) for k,a in orig['arms'].items()))
            base = arms['none']
            for a in arms.values():
                arm(a,base,row['price']['calls']-4)
            subset = arms['subset']
            compared = ('none','once','local','reverse','constant','permuted','uniform',row['comparison']['choice'])
            fj_pass = (subset['safe_gain'] and subset['cost'] <= arms['full']['cost']
                       and all(subset['cost'] < arms[k]['cost'] for k in compared)
                       and p['reads']['part']['rows'] < p['reads']['full']['rows'])
            require(row['passes'] is fj_pass)
            action = decision['budgets'][b]['decision']['action']
            selected = arms[action]
            totals['queries'] += action == 'subset'
            totals['safe'] &= not any(selected[k] for k in ('wrong','false','old_missed'))
            totals['chosen'] += selected['right']
            totals['oracle'] += max(base['right'],subset['right'])
            for k in ('none','subset','permuted'):
                totals[k] += arms[k]['right']
        totals['passes'] = (totals['safe'] and totals['queries'] in (1,2)
                            and totals['chosen'] > max(totals[k] for k in ('none','subset','permuted')))
        summaries[b] = totals
    require(packed(data['summary']) == packed(summaries)
            and data['passes'] is all(r['passes'] for r in summaries.values()))


def faults(data):
    if data['native_read'] is False:
        verify_local(data)
        damaged = deepcopy(data)
        damaged['choices']['panels']['markt']['budgets']['bits']['decision']['action'] = 'none'
        try:
            verify_local(damaged)
        except ValueError:
            return 1
        raise ArithmeticError('changed FN2 decision')
    verify(data)
    paths = [('summary','calls','chosen'), ('summary','bits','queries'),
             ('panels','markt','reads','part','bytes_read'),
             ('panels','hafen','budgets','bits','price','sent'),
             ('choices','panels','atelier','budgets','calls','decision','estimate')]
    paths += [('panels','markt','budgets','bits','arms',a,'right')
              for a in ('none','local','subset','permuted','uniform','full','shuffled')]
    for path in paths:
        damaged = deepcopy(data)
        obj = damaged
        for key in path[:-1]:
            obj = obj[key]
        obj[path[-1]] += 1
        try:
            verify(damaged)
        except ValueError:
            continue
        raise ArithmeticError('undetected change '+str(path))
    return len(paths)
