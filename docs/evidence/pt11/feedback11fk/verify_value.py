"""Standard library audit of FN. Independent of training and selection code."""
from copy import deepcopy
from random import Random
import re


def require(condition):
    if not condition:
        raise ValueError('inconsistent PT11FN record')


def digest(value):
    require(type(value) is str and re.fullmatch('[a-f0-9]{64}', value))


def check_path(arm, base, n, fee, contacts, inventory, hints):
    for k in ('sent','received','calls','bits','right','wrong','missing','false',
              'abstained','cost','old_missed','vector_bytes'):
        require(type(arm[k]) is int and arm[k] >= 0)
    for k in ('model','path','pin'):
        digest(arm[k])
    requests = arm['requests']
    require(arm['sent'] == fee*contacts and arm['received'] == 3*contacts
            and arm['calls'] == contacts and arm['bits'] == (fee+3)*contacts)
    require(len(requests) == len(set(requests)) == contacts-4
            and all(type(x) is int and 0 <= x < inventory for x in requests))
    require(arm['vector_bytes'] == (64*(3+n) if n else 0)
            and arm['hints'] == hints and len(hints) == n
            and all(type(x) is int and 0 <= x <= 100 for x in hints))
    solved = set(arm['solved'])
    require(all(type(i) is int and 0 <= i < 36 for i in solved)
            and sorted(solved) == arm['solved'] and len(solved) == arm['right']
            and sorted(solved-base) == arm['gained'] and sorted(base-solved) == arm['lost'])
    require(arm['wrong'] == arm['false'] == arm['old_missed'] == 0
            and arm['abstained'] == 15 and arm['cost'] == arm['missing'] == 36-len(solved))


def verify(data):
    require(data['schema'] == 'vw-fn-1' and data['native_read'] is False
            and type(data['published']) is int and data['published'] == 0)
    require(len(data['history']) == len(data['test']) == 24)
    panels = data['history'] + data['test']
    for k in ('exam','plan','public'):
        require(len({p[k] for p in panels}) == 48)
        for p in panels:
            digest(p[k])
    passes = {}
    for b in ('bits','calls'):
        past = []
        actions = set()
        wins = losses = opportunities = 0
        totals = dict(none=0, subset=0, permuted=0, chosen=0)
        for i,p in enumerate(panels):
            require(p['start'] == 113680+i and set(p['budgets']) == {'bits','calls'})
            row = p['budgets'][b]
            require(set(row) == {'features','forecast','decision','none','subset','permuted'}
                    | ({'chosen'} if i >= 24 else set()))
            n, full = p['candidates'], p['available']
            require(type(n) is type(full) is int and 0 <= n < full)
            fee = 2+(full-12-1).bit_length()
            contacts = 144//(fee+3) if b == 'bits' else 12
            base = row['none']
            require(all(base[k] == row['forecast'][k] for k in ('sent','received','bits','calls')))
            digest(row['forecast']['forecast_path'])
            require(0 <= row['forecast']['estimate'] <= 36)
            solved = set(base['solved'])
            check_path(base,solved,0,fee,contacts,full,[])
            hints = row['subset']['hints']
            check_path(row['subset'],solved,n,fee,contacts,full,hints)
            shuffled = hints.copy()
            Random(11051).shuffle(shuffled)
            check_path(row['permuted'],solved,n,fee,contacts,full,shuffled)
            if hints == shuffled:
                require(row['subset'] == row['permuted'])
            if not n:
                require(row['subset'] == base)
            x = row['features']
            require(len(x) == 4 and all(type(f) is float and 0 <= f <= 1 for f in x)
                    and x[1] == n/full and (4*x[0]).is_integer() and (36*x[2]).is_integer())
            gain = row['subset']['right']-len(solved)
            if i < 24:
                require(row['decision'] is None)
                past.append((x,gain))
                continue
            order = sorted(range(24),key=lambda j: sum(abs(x[t]-past[j][0][t]) for t in range(4)))
            expected = sum(past[j][1] for j in order[:5])/5
            action = 'subset' if n and expected > 0 else 'none'
            require(row['decision'] == dict(nearest=order[:5],estimate=expected,action=action)
                    and row['chosen'] == row[action])
            actions.add(action)
            opportunities += gain > 0
            wins += row['chosen']['right'] > len(solved)
            losses += row['chosen']['right'] < len(solved)
            for name in totals:
                totals[name] += row[name]['right']
        chosen = totals.pop('chosen')
        passes[b] = len(actions) == 2 and opportunities >= 4 and wins > losses and chosen > max(totals.values())
    require(data['passes'].keys() == passes.keys()
            and all(data['passes'][k] is flag for k,flag in passes.items())
            and data['eligible'] is all(passes.values()))


def faults(data):
    verify(data)
    cases = [('decision','estimate',50), ('decision','nearest',[0]*5),
             ('none','received',0), ('subset','vector_bytes',-1),
             ('permuted','hints',[101]), ('chosen','model','0'*64),
             ('chosen','gained',[36]), ('chosen','solved',[36]),
             ('none','old_missed',1), ('subset','requests',[]),
             ('forecast','calls',2), ('chosen','wrong',1)]
    for name,key,value in cases:
        damaged = deepcopy(data)
        damaged['test'][1]['budgets']['bits'][name][key] = value
        try:
            verify(damaged)
        except ValueError:
            continue
        raise ArithmeticError('undetected change: '+name+'/'+key)
    return len(cases)
