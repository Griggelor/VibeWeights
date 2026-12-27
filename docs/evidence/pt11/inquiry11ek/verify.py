"""Offline byte and semantic checks. No external Python dependencies."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, pstdev


def check(ok, label):
    if not ok:
        raise ValueError(label)


def inquiry(report):
    check(report['published'] == 0 and report['limits'] == dict(bits=144, calls=12), 'plan')
    check(report['donor']['verified_bytes'] == 2588964370, 'donor')
    for budget in ('bits', 'calls'):
        arms = report['budgets'][budget]
        check(len(arms) == 11, 'arm count')
        for key, arm in arms.items():
            runs = arm['runs']
            check(len(runs) == 16, 'seeds')
            for i, x in enumerate(runs):
                check(x['calls'] == sum(x['kinds'].values()) == sum(x['answers'].values())
                      and x['bits'] == x['sent']+x['received'] and x[budget] <= report['limits'][budget],
                      'cost ledger')
                check(x['sent'] == 9*x['calls']-x['kinds'].get('scene', 0)
                      and x['received'] == 3*x['calls']-2*x['kinds'].get('counter', 0), 'wire width')
                check(x['right']+x['wrong']+x['missing'] == 36 and x['false']+x['abstained'] == 15
                      and x['cost'] == 36-x['right']+4*(x['wrong']+x['false']), 'context count')
                if i == 0:
                    e = x['events']
                    check(e['right'] == 24*x['right'] and e['wrong'] == 12*x['wrong']
                          and e['false'] == 12*x['wrong']+24*x['false']
                          and e['calls'] == 36*(x['right']+x['wrong']+x['false'])
                          and e['missing']+e['wrong']+e['right'] == 864
                          and e['abstained']+e['false'] == 972, 'downstream')
            a = arm['stats']
            check(all(a[k] == mean(r[k] for r in runs) for k in
                      ('cost','calls','bits','right','wrong','false','old_missed','sent','received'))
                  and a['sd'] == pstdev(r['cost'] for r in runs), 'statistics')
            if key in ('active','confirmed','native'):
                refs = ['initial','silent','direct','random','uncertain']
                if key != 'active':
                    refs += ['active','frequent','random_word']
                if key == 'native':
                    refs += ['confirmed','shuffled']
                safe = all(not (x['wrong'] or x['false'] or x['old_missed']) for x in runs)
                win = safe and a['cost'] < min(arms[k]['stats']['cost'] for k in refs)
                check(win == arm['passes'], 'admission')
                direct = arms['direct']['stats']
                check(arm['saves'] == (win and a['right']*direct['bits'] > a['bits']*direct['right']),
                      'efficiency')


def growth(data, reference):
    base = reference['budgets']['bits']['confirmed']['runs'][0]
    check(data['context'] == base['model'] and data['published'] == 0, 'wrong context reader')
    check([x['seed'] for x in data['rows']] == list(range(16)), 'missing sequence')
    for x in data['rows']:
        check(x['lifecycle'] == [0,1,0,1] and x['pending']+sum(x['blocked'].values()) == 108, 'growth')
        for key, arm in x['arms'].items():
            e = arm['events']
            check(len(arm['path']) == {'full':9, 'empty':0}.get(key,4)
                  and e['right'] + e['missing'] == 864 and e['abstained'] == 972
                  and not e['false'] and not e['wrong'], 'role outcome')
        check(x['arms']['full']['events']['right'] == base['events']['right']
              and not x['arms']['empty']['events']['calls'], 'role controls')
    stats = data['stats']
    for k in stats:
        check(stats[k]['mean'] == mean(r['arms'][k]['events']['right'] for r in data['rows']), 'yield')
    check(data['advantage'] == (stats['need']['mean'] > max(stats[k]['mean'] for k in ('random','first'))),
          'growth result')


def verify(root):
    index = json.loads((root/'index.json').read_bytes())
    reports = {}
    for name, info in index['reports'].items():
        raw = (root/name).read_bytes()
        check(sha256(raw).hexdigest() == info['sha256'] and len(raw) == info['bytes'], name)
        reports[name] = json.loads(raw)
    for panel in ('ek','next'):
        report = reports[panel+'.json']
        inquiry(report)
        growth(reports['growth-'+panel+'.json'], report)
    c = reports['council11el.json']
    check(c['arms']['repaired'] == c['arms']['clean'] and c['arms']['full']['right'] == 144
          and c['historical']['eh3']['full']['unsupported'] == 192, 'EL')
    m = reports['places11em.json']
    check(m['local_success'] and not m['correlated_safe']
          and m['trial']['joint']['arms']['correlated']['false_pair'] == 12
          and sum(r['rows'] for r in m['retained'].values()) == 3864
          and not any(r['changes'] for r in m['retained'].values()), 'EM')
    n = reports['durable11en.json']
    check(len(n) == 3 and sum(r['accepted'] for r in n) == 69
          and all(len(r['revisions']) == 3 and r['exits'] == [47,48] for r in n)
          and sum(x['reused'] for r in n for x in r['revisions']) == 93, 'EN')
    check(len(reports['timing.json']['seconds_per_16_starts']) == 22, 'timing')
    print('Seven reports and one timing record verified. No models executed.')


if __name__ == '__main__':
    verify(Path(__file__).resolve().parent)
