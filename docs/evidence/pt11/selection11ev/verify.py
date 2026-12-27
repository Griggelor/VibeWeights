"""Recompute accounting, treatment comparisons and negative findings offline."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path(__file__).resolve().parent
REPORTS = ('value11ev','counter11ev','restore11ev2','restore11ev3','binding11ew',
           'contrast11ew2','registry11ex','cached11ex2','sparse11ey','revisit11ez')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify_runs(data, start, groups, arms):
    seeds = list(range(start,start+16))
    check(data['published']==0 and data['budget']==6 and data['seeds']==seeds, 'protocol')
    check(set(data['groups'])==set(groups.split()),'profiles')
    for profile in data['groups'].values():
        check(set(profile)==set(arms.split()),'policies')
        for label, arm in profile.items():
            runs = arm['runs']
            check([r['seed'] for r in runs]==seeds,'missing or reordered row')
            for r in runs:
                check(r['net']==r['right']-4*r['wrong']==sum(r['trajectory'])
                      and len(r['trajectory'])==10 and r['old']==40
                      and r['right']+r['wrong']+r['open']==320
                      and r['events']==(320 if r['seed']==start else 0), 'exam')
                for k in ('','early_'):
                    check(0<=r[k+'errors']<=r[k+'bought']<=r['early_spend' if k else 'spent']<=60
                          and r['early_spend' if k else 'spent']<=4*r[k+'bought'], 'budget')
                m = r['reviews']
                check(min(*m.values(),r['pending'])>=0 and m['unused']<=m['first']+r['pending']
                      and m['corrected']<=m['first']
                      and m['first']+m['skipped']<=r['bought']+r['early_bought']
                      <=m['first']+m['skipped']+r['pending'],'reviews')
                if label=='silent':
                    check(r['open']==320 and r['bought']==r['early_bought']==0,'abstention')
                if start!=120:
                    after = r['other'][10:]
                    check(all(len(r[k])==20 and all(type(n) is int and n>=0 for n in r[k])
                              for k in ('former','other')) and
                          sum(after)+sum(r['former'][10:])==r['bought']
                          and sum(r['other'][:10])+sum(r['former'][:10])==r['early_bought']
                          and next((i for i,n in enumerate(after) if n),None)==r['wait'],'sources')
            if start!=120:
                check(arm['missed']==sum(r['wait'] is None for r in runs),'misses')
            scores = [r['net'] for r in runs]
            check((arm['low'],arm['high'],arm['sd'])==
                  (min(scores),max(scores),pstdev(scores)),'dispersion')
            for k in ('net','right','wrong','open','spent','bought','errors'):
                check(arm[k]==mean(r[k] for r in runs),'mean '+k)
    return data['groups']


def trials(d):
    ev, counter, second, third = (d[n] for n in REPORTS[:4])
    basic = 'periods latest credit need random silent'
    g = verify_runs(ev,120,'stable role both neutral',
                    'joint ratio recent no_quality no_channel '+basic)
    averages = {a:mean(g[k][a]['net'] for k in ('stable','role','both')) for a in g['stable']}
    check(averages==ev['mean']==counter['mean'],'independent calculation')
    check(ev['passed'] and averages['joint']>max(averages[a] for a in basic.split())
          and not ev['beats_ratio'] and averages['joint']<averages['ratio'],'EV comparison')
    check(counter['checked']==dict(basic=7680,optimal=5120,ratio=1280,rows=704),'coverage')
    for a,changed,x,y in [('joint',51,4265,4290),('ratio',53,4717,4739)]:
        check(counter['fixed_history'][a]==dict(changed=changed,exact=x,ratio=y,rounds=480)
              and 48*averages[a]==(x if a=='joint' else y),'one-step changes')
    h = verify_runs(second,160,'stable swap recover','joint ratio no_channel decay window')
    def edge(k):
        return h[k]['decay']['net']-max(h[k][a]['net'] for a in ('ratio','window'))
    check(second['wins_swap'] and not second['stable_guard'] and edge('swap')>0>edge('stable'),
          'EV2 tradeoff')
    u = verify_runs(third,200,'stable swap recover collapse','shared separate ratio decay')
    avg = {a:mean(u[k][a]['net'] for k in ('stable','swap')) for a in u['stable']}
    check(avg==third['mean'] and third['passed']==(avg['shared']>max(avg['ratio'],avg['decay']))
          and third['guard']==all(u[k]['shared']['net']>=u[k][a]['net']
                                  for k in ('stable','swap') for a in ('ratio','decay')),'EV3')


def language(d):
    one, two = d['binding11ew'], d['contrast11ew2']
    check(one['questions']==248 and one['branches']==two['branches']==8,'EW protocol')
    for arm in one['arms'].values():
        check(sum(arm['paths'].values())==sum(sum(m.values()) for m in arm['scores'].values())
              ==248,'EW paths')
    b = one['arms']['binding']
    check(b['scores']['separate']=={'correct':40} and b['scores']['unseen']=={'wrong':16}
          and b['scores']['unsupported']=={'lost':24} and b['responses']==448
          and one['arms']['more']['scores']['separate']=={'lost':40},'binding')
    labels = {'correct':'right','withheld':'abstained'}
    for a, want in [('ew',(96,0,136,40)),('guard',(24,72,16,160)),
                    ('reviewed',(48,48,16,160)),('unscoped',(56,40,24,152))]:
        scores = two['scores'][a]
        observed = Counter()
        for k,r in scores.items():
            if '/' not in k:
                observed.update(r)
        for k,r in b['scores'].items():
            check(scores['previous/'+k]=={labels.get(x,x):n for x,n in r.items()},'retention')
        check(tuple(observed[k] for k in ('right','lost','wrong','abstained'))==want
              and sum(observed.values())==272 and sum(scores['diag/cross'].values())==480
              and sum(scores['diag/same'].values())==120,'crossed cases')
    check(two['costs']==dict(ew_bytes=b['bytes'],ew_responses=b['responses'],
                             extra_bytes=5696,extra_responses=120),'lesson cost')


def registry(d):
    reg, cache = d['registry11ex'],d['cached11ex2']
    check([r['reverse'] for r in reg['runs']]==[False,True],'EX variants')
    for r in reg['runs']:
        check(r['full']['new']==12 and r['after_origin']['new']==6
              and r['after_origin']['absent']==6 and r['after_withdraw']['new']==3
              and r['after_withdraw']['absent']==9 and r['final_revision']==17
              and all(r[k]['old']==2 for k in ('full','after_origin','after_withdraw')),'withdrawal')
    for a,b,n in zip(reg['growth'],cache['checkpoints'],(8,32,128),strict=True):
        check(a['changes']==b['changes']==n and a['tip']==b['tip']
              and b['paths']==dict(hit=5,verified=10) and a['work']==b['work_bytes']
              and a['revision']==b['revision']==n+6==b['final_revision']-6,'reader')
    check(cache['withdrawal']['revision']==141 and cache['withdrawal']['path']=='verified',
          'external change')


def donor(data):
    trace = data['donor']
    check(trace['selected']==32 and data['limits']=={'bits':144,'calls':12}
          and set(data['budgets'])=={'bits','calls'} and not data['published'],'EY protocol')
    for arm, words, rows in (('part',35,61),('full',157,225)):
        r = trace[arm]
        check(r['calls']==len(r['pieces'])==words and r['rows']==rows
              and r['bytes_read']==2176*rows and r['verified_bytes']==2588964370
              and r['revision']=='5b39047f897f55256877fd3b2c8127516fe4d198','native weights')
    for unit, arms in data['budgets'].items():
        check(set(arms)==set(('active confirmed direct frequent initial native permuted random '
                              'random_word shuffled silent subset uncertain uniform').split()),'EY arms')
        for key, arm in arms.items():
            rows = arm['runs']
            check(len(rows)==16, 'orders')
            for r in rows:
                check(r['right']+r['missing']+r['wrong']==36 and r['abstained']+r['false']==15
                      and r['cost']==r['missing']+5*r['wrong']+4*r['false']
                      and r['bits']==r['sent']+r['received']
                      and r[unit]<=data['limits'][unit], 'EY accounting')
            for k in ('right','wrong','false','old_missed','cost','calls','bits'):
                check(arm['stats'][k]==mean(r[k] for r in rows),'EY average')
            if key in ('confirmed','native','subset','permuted','uniform'):
                check(all((r['right'],r['cost'],r['false'],r['wrong'],r['old_missed'])==
                          (13,23,0,0,0) for r in rows) and len({r['transcript'] for r in rows})==1,
                      'neutral donor')
        check(not arms['subset']['passes'] and arms['subset']['runs'][0]['transcript']!=
              arms['confirmed']['runs'][0]['transcript'],'no general gain')


def revisit(d,index):
    data = d['revisit11ez']
    check(data['published']==0 and data['source']==index['reports']['restore11ev3']['sha256']
          and set(data['groups'])==set(d['restore11ev3']['groups']), 'source binding')
    primary = ('parent','immediate','mature','random','target')
    later = ('settled','late_random','late_target')
    check(set(data['mean'])=={'regular','stress'},'feedback scenarios')
    for mode, averages in data['mean'].items():
        check(set(averages)==set(primary+later),'variants')
        for name,value in averages.items():
            rows = []
            for group,pair in data['groups'].items():
                arms = pair[mode]
                check(set(pair)==set(data['mean']) and set(arms)==set(averages),'EZ controls')
                baseline = d['restore11ev3']['groups'][group]['shared']['runs']
                for i,(base,r) in enumerate(zip(baseline,arms[name],strict=True)):
                    check(r['seed']==base['seed'] and arms['parent'][i]['model']==base['model']
                          and r['feedback']==arms['parent'][i]['feedback']
                          and r['changed']==arms['parent'][i]['changed']
                          and (mode=='stress' or (r['changed']==0 and r['feedback']==base['state'])),
                          'same history')
                    check(r['old']==4 and r['events']==(320 if i==0 else 0)
                          and r['net']==r['right']-4*r['wrong']
                          and r['right']+r['wrong']+r['open']==640, 'reuse')
                    check(r['spent'] in (0,2,4,6)
                          and r['lost']+r['stopped']+r['spent']//2==r['removed']
                          and r['repaired']+r['new_wrong']<=r['spent']//2
                          and (name in ('random','target','late_random','late_target')
                               or r['spent']==0),'replacement cost')
                    if name in later and mode=='regular':
                        check(r['lost']==r['new_wrong']==0,'mature feedback')
                    rows.append(r)
            check(mean(r['net'] for r in rows)==value, 'reuse net')
    scores = data['mean']['regular']
    check(data['hold'] and scores['mature']>scores['parent'] and data['repeat']
          and scores['target']>max(scores['random'],scores['mature']),'EZ comparison')
    # Retain exactly the original five-arm result before the extra probes.
    for arms in [*data['mean'].values(),*(a for g in data['groups'].values() for a in g.values())]:
        for name in later:
            del arms[name]
    raw = json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
    check(sha256(raw).hexdigest()==index['primary_ez'],'original EZ rows')


def main(root=ROOT):
    index = json.loads((root/'index.json').read_bytes())
    check(set(index['reports'])==set(REPORTS),'index')
    reports = {}
    for name in REPORTS:
        raw = (root/(name+'.json')).read_bytes()
        check(index['reports'][name]==dict(bytes=len(raw),sha256=sha256(raw).hexdigest()),name)
        reports[name] = json.loads(raw)
    check(all(job['expected']==index['reports']['sparse11ey']['sha256']
              for job in index['native']) and len(index['native'])==2,'EY jobs')
    trials(reports)
    language(reports)
    registry(reports)
    donor(reports['sparse11ey'])
    revisit(reports,index)
    print('10 reports verified, 1200 learning histories, 448 EY runs and 1024 EZ branches.')


if __name__ == '__main__':
    main()
