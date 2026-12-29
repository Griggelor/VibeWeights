"""Offline byte and semantic verification. No imported model or donor code."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from verify_fd import faults as fd_faults

HERE = Path(__file__).resolve().parent
PROFILES = ('routine','fault','kin','shift')
TEACHING = ('stable','swap','recover','collapse')
ARM1 = ('parent','delay','hold','free','random','frequent','learned')
ARM2 = ('frequent','independent','learned','projected','cautious','conserve')
FILES = {'head11fa','assess11fa','confidence11fa2','inquiry11fb','resume11fc','review11fc',
         'pivot11fd','local11fd','ceiling11fd','errors11fa','initiative11fe'}


def check(condition, name):
    if not condition:
        raise ValueError(name)


def verify_rows(rows, arms, first):
    expected = {(seed, g, p) for seed in range(first, first+16) for g in TEACHING for p in PROFILES}
    histories = {}
    for key, scores in rows:
        check(key in expected and set(scores)==set(arms), 'missing or repeated trial')
        expected.remove(key)
        for name, result in scores.items():
            r = result
            check(all(type(r[k]) is int and r[k]>=0 for k in (
                'right','wrong','open','checked','taught','spent','missing','linked',
                'lost','new_wrong','regained','repaired','preserved')), 'invalid count')
            check(r['net']==r['right']-4*r['wrong'] and r['right']+r['wrong']+r['open']==640,
                  'scoring or coverage')
            check(r['spent']==r['checked']+2*r['taught']<=6 and r['linked']<=r['checked']
                  and r['missing']<=r['checked']+r['taught'], 'unaccounted charges')
            check(r['lost']+r['new_wrong']==r['regained'] and r['preserved']==r['repaired'],
                  'withdrawal or collateral loss')
            check(r['old']==4 and r['events']==320*(key[0]==first), 'anchor or event')
            if name in ('independent','projected','cautious','conserve'):
                check(r['linked']==0, 'paid for an echo')
            check(r['history']==histories.setdefault(key[:2],r['history']), 'different parent')
        check(len({sum(s[k] for k in ('kept','held','checked','taught'))
                   for s in scores.values()})==1, 'different notices')
        if 'conserve' in scores:
            before, after = scores['learned'], scores['conserve']
            check(before['model']==after['model'] and before['spent']-after['spent']==before['linked']
                  and before['net']==after['net'], 'no-reallocation control')
    check(not expected and len(histories)==64, 'missing histories')


def fa(reports):
    a, b = reports['assess11fa'], reports['confidence11fa2']
    check(a['calibration']==b['calibration'] and a['published']==b['published']==0
          and a['head']==reports['head11fa'] and len(set(b['omitted']))==24, 'head or splits')
    check(a['calibration']['counts']==[694,220,177] and a['calibration']['spent']==574
          and a['calibration']['missing']==50 and a['calibration']['episodes']==96,
          'different calibration')
    check(set(a['groups'])==set(PROFILES), 'profiles')
    rows = []
    for p, group in a['groups'].items():
        check(set(group)==set(ARM1), 'arms')
        for samples in zip(*group.values(), strict=True):
            check(len({(r['seed'],r['group']) for r in samples})==1, 'unpaired')
            rows.append(((samples[0]['seed'],samples[0]['group'],p), dict(zip(group,samples,strict=True))))
        check(a['means'][p]=={arm:mean(x['net'] for x in group[arm]) for arm in ARM1}, 'profile mean')
    verify_rows(rows, ARM1, 240)
    check(a['overall']=={arm:mean(d[arm]['net'] for _,d in rows) for arm in ARM1}
          and a['overall']['learned']==201.73046875 and a['passed'] is True, 'FA mean')
    rows = [((r['seed'],r['group'],r['profile']),
             {arm:dict(item,history=r['history']) for arm,item in r['arms'].items()}) for r in b['rows']]
    verify_rows(rows, ARM2, 256)
    check(b['overall']=={arm:mean(d[arm]['net'] for _,d in rows) for arm in ARM2}
          and b['overall']['projected']==224.31640625 and b['passed'] is True
          and b['improved'] is False, 'FA2 mean')
    check(sum(d['learned']['linked'] for _,d in rows)==133, 'saved contacts')


def fb(reports):
    b = reports['inquiry11fb']
    check(b['branches']==8 and b['seeds']==list(range(8)) and b['budget']==12, 'FB starts')
    for scenario, right, total in (('normal',(229,155,156),640), ('inverse',(276,214,211),896)):
        for mode, value in zip(('adaptive','frequency','random'),right,strict=True):
            key = scenario+'/'+mode
            s = b['scores'][key]
            check(s['order']==s['canonical']==dict(right=value, lost=total-value, abstained=1600-total)
                  and sum(b['order_right_by_seed'][key])==value, 'FB answers')
            check(s['novel']==dict(right=64,wrong=64,lost=64,abstained=64)
                  and s['stable']==dict(lost=total) and s['shift']==dict(abstained=total),
                  'FB unfamiliar context')
            check(b['costs'][key]['responses']==768 and s['without_order']==s['without_reviews']
                  ==dict(lost=total,abstained=1600-total), 'FB controls')


def fc(reports):
    rows = reports['resume11fc']
    check([(r['active'],r['reverse']) for r in rows]==[(n,v) for n in (1,2,4) for v in (False,True)],
          'FC sizes')
    for r in rows:
        n = r['active']
        for field,size in [('full',n),('corrected_source',max(1,n-1)),('withdrawn',max(0,n-2))]:
            check(r[field]['old']==2 and r[field].get('new',0)==3*size, 'FC membership')
    for r, target, old in zip(reports['review11fc'], ['manager','assistant'], ['assistant','manager'], strict=True):
        check(r['before']==[target,target,old,None] and r['reviewed']==[None,target,old,None]
              and r['after']==[None,target,old,target] and r['charges']==2
              and r['action']=='hold' and r['restored']=='keep', 'FC review scope')


def fe(reports):
    a, e = reports['assess11fa'], reports['initiative11fe']
    check(e['base']==a['calibration'] and e['published']==0 and e['calibration']['spent']==576
          and sum(e['calibration']['gains'].values())==576, 'FE calibration')
    groups = reports['errors11fa']
    check(set(groups)==set(PROFILES), 'FA audit profiles')
    for p, paths in groups.items():
        check(set(paths)=={'frequent','learned','hold'}, 'FA audit arms')
        for k,r in paths.items():
            check(sum(r.values())==sum(x['wrong'] for x in a['groups'][p][k]), 'FA errors')
    expected = {(seed,g,p) for seed in range(272,288) for g in TEACHING for p in PROFILES}
    arms = {'initiative','previous','demand','random','stop'}
    history = {}
    for trial in e['rows']:
        key = trial['seed'],trial['group'],trial['profile']
        check(key in expected and set(trial['arms'])==arms
              and trial['binding']==history.setdefault(key[:2],trial['binding']), 'FE starts')
        expected.remove(key)
        base = trial['arms']['stop']
        check(base['paid']==0 and base['caught']==base['lost']==0, 'FE baseline')
        for name, row in trial['arms'].items():
            check(0<=row['missing']<=row['paid']<=trial['available']
                  and 0<=trial['prior']<=6-row['paid'], 'FE budget')
            check(row['right']+row['open']+row['wrong']==640 and row['old']==4
                  and row['net']==row['right']-4*row['wrong'], 'FE net')
            check(row['missed']+row['caught']==base['missed']
                  and row['wrong']+row['caught']==base['wrong']
                  and row['right']+row['lost']==base['right'], 'FE changes')
    check(not expected and e['means']=={k:mean(r['arms'][k]['net'] for r in e['rows']) for k in arms}
          and e['passed'] is True and e['means']['initiative']==202.83984375, 'FE result')


def main():
    index = json.loads((HERE/'index.json').read_bytes())
    check(set(index['files'])==FILES, 'unexpected inventory')
    reports = {}
    for name, meta in index['files'].items():
        raw = (HERE/(name+'.json')).read_bytes()
        check(meta==dict(bytes=len(raw),sha256=sha256(raw).hexdigest()), 'file '+name)
        reports[name] = json.loads(raw)
    check(reports['assess11fa']['calibration']['pin']==index['files']['head11fa']['sha256']
          and index['native']['expected']==index['files']['pivot11fd']['sha256'], 'head or artifact')
    for fn in (fa,fb,fc,fe):
        fn(reports)
    fd_faults(*(reports[k] for k in ('local11fd','ceiling11fd','pivot11fd')))
    for fn,path,value in (
        (fe,('initiative11fe','rows',0,'prior'),7),
        (fe,('initiative11fe','rows',1,'arms','initiative','caught'),999),
        (fe,('errors11fa','routine','learned','check'),0),
        (fa,('assess11fa','groups','kin','learned',0,'spent'),7),
        (fa,('assess11fa','groups','shift','free',0,'regained'),999),
        (fa,('confidence11fa2','rows',0,'arms','conserve','model'),'bad'),
        (fa,('confidence11fa2','rows',0,'arms','independent','linked'),1),
        (fb,('inquiry11fb','scores','normal/adaptive','novel','wrong'),0),
        (fb,('inquiry11fb','costs','normal/random','responses'),769),
        (fc,('resume11fc',4,'withdrawn','new'),9),
        (fc,('review11fc',0,'reviewed',3),'manager')):
        edited = deepcopy(reports)
        target = edited
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        try:
            fn(edited)
        except ValueError:
            continue
        raise ArithmeticError('undetected change '+str(path))
    print('Eleven files verified, including 4608 FA/FA2/FE branches. Nineteen mutations rejected.')


if __name__ == '__main__':
    main()
