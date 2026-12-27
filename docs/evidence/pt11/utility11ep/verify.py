"""Recompute accounting, selection criteria and retained counterexamples offline."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def selectors(data, start, policies, chosen):
    groups = data['groups']
    check(data['published'] == 0 and data['seeds'] == list(range(start, start+16)), 'protocol')
    check(set(groups) == {'flat','stable','shift'} | ({'rotate'} if start else set()), 'groups')
    for group in groups.values():
        arms = group['arms']
        check(set(arms) == set(policies.split()), 'selection controls')
        for label, arm in arms.items():
            rows = arm['runs']
            hits = [r['right'] for r in rows]
            check(len(rows) == 16 and (arm['mean'], arm['sd'], arm['low'], arm['high']) ==
                  (mean(hits), pstdev(hits), min(hits), max(hits)), 'means or range')
            for i, r in enumerate(rows):
                check(len(r['trajectory']) == 10 and all(0 <= n <= 32 for n in r['trajectory'])
                      and r['right'] == sum(r['trajectory']) and r['right']+r['absent'] == 320,
                      'incomplete chronology')
                check(r['wrong'] == r['unexpected'] == 0 and r['old'] == 40 and arm['safe'],
                      'unsafe role claim')
                events = r['events']
                check((not events if i else events.get('hit',0) == r['right'] and
                       events.get('absent',0) == r['absent'] and sum(events.values()) == 320),
                      'event disagreement')
                if label == 'mixture':
                    weights = r['short_share']
                    check(len(weights) == 20 and weights[0] == .5 and
                          all(0 < w < 1 for w in weights), 'forecast shares')
                if label in ('periods','latest','total','decay'):
                    check(not r['reviews'] and not r['pending'], 'supervised traffic')
        if not start:
            a, b = arms['need']['runs'], arms['unreviewed']['runs']
            check(all(x['snapshots'] == y['snapshots'] and x['choices'] == y['choices']
                      and not y['reviews'].get('observed') for x,y in zip(a,b)), 'no feedback')
        if start != 80:
            simple = ['need','random']+([] if start else ['first','balanced'])
            check(group['beats_simple'] == all(arms[chosen]['mean'] > arms[k]['mean']
                  for k in simple) and group['beats_lifetime'] ==
                  (arms[chosen]['mean'] > arms['lifetime']['mean']), 'comparison')
    if not start:
        passed = all(groups[g]['beats_simple'] for g in ('stable','shift'))
    else:
        avg = {a:mean(groups[g]['arms'][a]['mean'] for g in groups if g != 'flat')
               for a in policies.split()}
        controls = ('credit','lifetime') if start == 40 else ('latest','total','decay')
        passed = all(avg[chosen] > avg[k] for k in controls)
        if start == 80:
            check(avg == data['averages'] and data['visits_per_monitor'] == 640, 'traffic totals')
            paired = [sum(g['arms']['periods']['runs'][i]['right']-
                          g['arms']['latest']['runs'][i]['right']
                          for k,g in groups.items() if k != 'flat') for i in range(16)]
            check(sum(x > 0 for x in paired) == 15 and sum(paired) == 157, 'paired contrast')
    check(data['passed'] == passed == (start != 40), 'predeclared hypothesis')


def inquiry(data):
    donor = data['donor']
    check(donor['verified_bytes'] == 2588964370 and donor['bytes_read'] == 509184
          and donor['calls'] == len(donor['pieces']) == 154, 'native inputs')
    check(data['limits'] == dict(bits=144, calls=12) and data['published'] == 0, 'budget')
    for budget in ('bits','calls'):
        arms = data['budgets'][budget]
        check(len(arms) == 11, 'missing control')
        for k, arm in arms.items():
            rows, stats = arm['runs'], arm['stats']
            check(len(rows) == 16 and all(mean(r[n] for r in rows) == stats[n]
                  for n in ('cost','wrong','right','false','old_missed','calls','bits')), 'tuition')
            for r in rows:
                check(r['calls'] == sum(r['kinds'].values()) == sum(r['answers'].values()) and
                      r['sent'] == 10*r['calls']-2*r['kinds'].get('scene',0) and
                      r['received'] == 3*r['calls']-2*r['kinds'].get('counter',0) and
                      r['sent']+r['received'] == r['bits'] and r[budget] <= data['limits'][budget],
                      'bit accounting')
                check(r['right']+r['missing']+r['wrong'] == 36 and r['false']+r['abstained'] == 15
                      and r['cost'] == r['missing']+5*r['wrong']+4*r['false'], 'context costs')
            first = rows[0]
            e = first['events']
            check(e['right']+e['wrong']+e['missing'] == 864 and e['abstained']+e['false'] == 972
                  and e['right'] == 24*first['right'] and e['wrong'] == 12*first['wrong'] and
                  e['false'] == 12*first['wrong']+24*first['false'], 'numeric transfer')
        for key in ('confirmed','native'):
            stats = arms[key]['stats']
            controls = set(arms)-({key} if key == 'native' else {key,'native','shuffled'})
            win = (not (stats['wrong'] or stats['false'] or stats['old_missed']) and
                   all(stats['cost'] < arms[k]['stats']['cost'] for k in controls))
            direct = arms['direct']['stats']
            check(win == arms[key]['passes'] and arms[key]['saves'] == (win and
                  stats['right']*direct['bits'] > stats['bits']*direct['right']), 'comparison')
        check([arms[k]['stats']['right'] for k in ('confirmed','native','shuffled')] ==
              [6 if budget == 'bits' else 7, 6, 5] and not arms['native']['passes'], 'R2 advantage')


def branches(d, r, p):
    check(len(d['rows']) == 40 and d['event_model'], 'discovery')
    check(sum(v['events'] for x in d['rows'] for v in x['scores'].values()) == 2080, 'event count')
    for name, result in d['summary'].items():
        rows = [x for x in d['rows'] if x['arm'] == name]
        check(len(rows) == 8 and Counter(x['status'] for x in rows) == result['status'], 'proposal')
        for kind, counts in result['scores'].items():
            check(all(sum(x['scores'][kind][k] for x in rows) == v for k,v in counts.items()),
                  'summary')
        scores = result['scores']
        check(scores['new']['right'] == dict(counter=24,short=16,long=16,sentence=0,baseline=0)[name]
              and scores['retained']['right'] == 16 and scores['substitution']['wrong'] == 8,
              'novel and known')
    a, b = r['arms']['original'], r['arms']['expanded']
    check(r['answers'] == 272 and r['restored'] == 16 and b['responses']-a['responses'] == 32
          and a['scores']['alternative']['wrong'] == b['scores']['alternative']['withheld'] == 32
          and b['scores']['unrelated']['lost'] == b['scores']['unseen']['wrong'] == 16, 'tradeoff')
    check([x['reverse'] for x in p['reports']] == [False, True], 'opposite roles')
    for x in p['reports']:
        check(len(set(x['members'])) == 4 and x['orders'] == 24 and x['withdrawals'] == 4
              and x['distinct_sets'] == 16 and x['active'] != x['parent'], 'portfolio')
        check(x['final'] == dict(old=2,new=12,conflict=4,mixed=12,denied=8,alien=1,events=78)
              and x['removed'] == dict(old=8,new=36,conflict=12,mixed=24,denied=24,alien=4,
                                       events=248,absent=12,released=4), 'joint transfer')
        check(x['prefixes']['new'] == 24*3*sum(range(1,5)) and
              x['prefixes']['denied'] == 24*2*sum(range(1,5)), 'intermediate branches')


def durability(r, es):
    check(r['hard_exits'] == 12 and [x['panel'] for x in r['results']] == ['ek','next'], 'restart')
    for x, hits in zip(r['results'], (14,8)):
        check(x['revision'] == 35 and x['full'] == 10 and x['additional'] == 7
              and x['retained_ek']+x['retained_eo'] == 3 and sum(x['total_by_teacher'].values()) == 17
              and x['served']['correct'] == hits == 153-x['served']['abstained'], 'teacher switch')
    arms = es['arms']
    check(es['local_success'] and not es['correlated_safe'] and len(arms) == 23
          and es['invocations'] == 3*sum(x['voted'] for x in arms.values()) == 540, 'source test')
    for a in arms.values():
        check(sum(a['rejected'].values())+a['voted'] == 12 and
              a['correct']+a['false_pair']+a['abstained'] == a['voted'], 'source counts')
    check(arms['clean_shared']['rejected'] == arms['all_shared']['rejected'] == {'pair':12}
          and arms['new']['correct'] == arms['independent_contact']['abstained'] == 12
          and all(arms[k]['false_pair'] == 12 for k in
                  ('hidden_edges','false_origins','miswired_matching')), 'correlated counterexamples')
    check(all(arms[k+'_'+str(i)]['abstained'] == 12 for i in range(2) for k in
              ('multiple_actions','relation','action_negation','location_negation')), 'operators')


def verify(root):
    index = json.loads((root/'index.json').read_bytes())
    reports = {}
    check(len(index['reports']) == 9 and index['reports']['probe.json']['sha256'] ==
          index['native']['report_sha256'], 'missing evidence')
    for name, entry in index['reports'].items():
        raw = (root/name).read_bytes()
        check(len(raw) == entry['bytes'] and sha256(raw).hexdigest() == entry['sha256'], name)
        reports[name] = json.loads(raw)
    selectors(reports['ep.json'], 0, 'credit lifetime need balanced first random unreviewed','credit')
    selectors(reports['ep2.json'], 40, 'credit lifetime need random mixture','mixture')
    selectors(reports['et.json'], 80, 'credit need random periods total latest decay','periods')
    inquiry(reports['probe.json'])
    branches(reports['discover11eq.json'],reports['retain11eq3.json'],reports['portfolio.json'])
    durability(reports['durable11er.json'],reports['origins11es.json'])
    print('PT11EP–EU: nine reports verified, including negative results.')


if __name__ == '__main__':
    verify(ROOT)
