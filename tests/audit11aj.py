"""Cross-check archived measurements against raw counts, seals and the six goals."""
from collections import Counter
import json
from pathlib import Path
import sys
from audit11ai import total

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = BASE/'state11aj'
SEEDS = (16521,16522,17521,17522)
BUDGETS = (8,16,32,64,128)


def read(name, folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def motion(goals):
    from bench11aj import run
    assert run() == read('bench')
    food = read('breakfast')
    for k in ('clock','end'):
        row = food[k]
        assert sum(row['people'])+food['capture']['excluded']==52
        for i,v in enumerate(row['hits']['movie']):
            assert 0<=v<=row['test']
            assert v-row['hits']['still'][i]==row['gains'][i]-row['losses'][i]
    clock = food['clock']
    goals['effect'] = all(20*(clock['hits']['movie'][i]-clock['hits']['still'][i])>=clock['test']
                          for i in [1,2])
    scenes = read('track')
    assert len({r['scene'] for r in scenes})==len(scenes)==7
    for r in scenes:
        for k,modes in r['stats'].items():
            counts = {sum(c.values()) for c in modes.values()}
            assert len(counts)==1
            n = counts.pop()
            assert 0<=r['coverage'].get(k,0)<=n<=r['events']
            if k in ('hidden','return'):
                assert n==r['events']
    stats = {k:{m:dict(sum((Counter(r['stats'][k][m]) for r in scenes),Counter()))
                for m in choices} for k,choices in scenes[0]['stats'].items()}
    n = sum(r['events'] for r in scenes)
    goals['return'] = (n>=20 and 20*(stats['return']['combined']['hit']-stats['return']['motion']['hit'])>=n
                       and 5*stats['hidden']['combined']['abstain']>=3*n)
    return dict(events=n,tracks=sum(r['tracks'] for r in scenes),stats=stats,
                coverage=dict(sum((Counter(r['coverage']) for r in scenes),Counter())))


def questions(goals):
    d = read('ask')
    w = d['withdrawal']
    assert len(set(w['sources']))==2 and w['removed_all_variants']==8
    assert w['reload_policy_equal'] and w['reload_test_equal']
    assert all(v['matched'] for v in [d['lazy'],w['after_lazy'],w['reload_lazy']])
    assert not any(d['preregistration']['rule_disagreements'].values())
    for arm in [*d['strategies'].values(), *d['natural_uncertain'].values(),w['after']]:
        assert sum(arm['choices'].values())==arm['n']==arm['correct']+arm['wrong']+arm['abstained']
        assert arm['logical_feature_calls']==arm['n']+arm['choices']['window']+arm['choices']['sensor']
        net = arm['correct']-arm['wrong']-sum(n*d['costs'][k] for k,n in arm['choices'].items())
        assert abs(net-arm['utility'])<1e-6
    v = {k:r['utility'] for k,r in d['strategies'].items()}
    goals['ask'] = v['learned']>max(n for k,n in v.items() if k!='learned')
    return v


def switches(goals):
    groups = []
    for batch in (1,5):
        for ref in read('course'+str(batch),BASE/'recall11af'):
            r = read('switch'+str(ref['seed']))
            assert r['seed']==ref['seed'] and r['proof']==ref['proof'] and r['text']==8704
            assert r['routes']==ref['safety']['1632']
            assert all(not x['changed'] and not x['missing'] for x in r['routes'].values())
            for name,n in [('stable',8),('revised',4)]:
                g = r['groups'][name]
                assert g['tasks']==n and g['applications']==128*n and g['paid_per_arm']==144*n
                assert g['expansion']['tried']==g['expansion']['restored']==n
                for a,d in g['decisions'].items():
                    assert d['returns']+d['confirmed']==d['proposals']<=n
                for k,v in g['selection_bias'].items():
                    assert v['cases']==g['decisions']['holdback']['proposals']*(128 if k=='fresh' else 48)
                    assert abs(v['net'])<=v['cases']
                for k,v in g['paired'].items():
                    a,b = k.split('_')
                    assert g['hits'][a]-g['hits'][b]==v['gains']-v['losses']
            groups.append(r['groups'])
    assert len(groups)==8
    data = total(groups)
    goals['holdback'] = (all(g['hits']['holdback']>=g['hits']['fixed'] for g in data.values()) and
                         sum(g['hits']['holdback']-g['hits']['open'] for g in data.values())>0)
    return data


def courses(goals):
    rows = [read('course'+str(i)) for i in SEEDS]
    assert read('reader')['hits']==rows[0]['arms']['grow']['curve'][-1]
    names = ('private','shared','grow')
    for seed,r in zip(SEEDS,rows):
        assert r['seed']==seed and r['protection']==read('course'+str(seed),BASE/'transfer11ai')['protection']
        assert r['text']==8704 and r['restart'] and r['clean_replay'] and r['withdrawn']>=2
        assert r['sizes']=={'flower':[320,120,80],'film':[598,154,280]}
        for k,v in r['arms'].items():
            assert v['steps']==1536 and v['exposures']==92376 and v['slots']==50304
            assert v['checked']==(0 if k=='shared' else 34280)
            assert all(0<=a<=80 and 0<=b<=280 for a,b in v['curve'])
            assert len(v['photo_units'])==12
        units = [24]+r['arms']['grow']['photo_units']
        assert all(b-a in (0,4) for a,b in zip(units,units[1:]))
        for case in r['methods']['faelle'].values():
            for m in case.values():
                assert 0<=m['gesamt']<=min(m['weg'],m['gruppen'],m['deutung']*280)<=m['n']==280
    m = total(r['methods']['faelle'] for r in rows)
    goals['method'] = all(m[k]['vorschlag']['deutung']==4 and m[k]['vorschlag']['gesamt']>=672
                          for k in ('nand','nor','xnor'))
    first = {}
    for mode in (*names,'raw'):
        first[mode] = {}
        for task in rows[0]['transfer']:
            curves = [r['transfer'][task][mode] for r in rows]
            assert all(len(c)==5 and all(0<=x<=256 for x in c) for c in curves)
            first[mode][task] = [next((n for n,h in zip(BUDGETS,c) if h>=192),None) for c in curves]
    reached = {k:sum(v is not None for family in tasks.values() for v in family) for k,tasks in first.items()}
    def beats(k):
        common = [(a,b) for task in first[k] for a,b in zip(first['grow'][task],first[k][task])
                  if a is not None and b is not None]
        return reached['grow']>reached[k] or (reached['grow']==reached[k] and sum(a-b for a,b in common)<0)
    goals['course'] = all(beats(k) for k in names[:2])
    return dict(hits=total(r['transfer'] for r in rows), first=first,reached=reached,methods=m,
                curves={k:total(r['arms'][k]['curve'] for r in rows) for k in names})


def diagnostics():
    rows = read('pair')
    oracle = read('oracle')
    for group in (oracle,rows):
        assert [r['seed'] for r in group]==list(SEEDS)
        for r in group:
            assert [v['n'] for v in r['results']]==list(BUDGETS)
    for r in rows:
        prior = read('course'+str(r['seed']))['transfer']['flower_film']['grow']
        assert [v['original'] for v in r['results']]==prior
        assert all(v['chosen']==v[v['selected']] and v['covered']<=v['n'] for v in r['results'])
    for r in oracle:
        assert all(v['known']+v['derived']==v['correct']==256-v['abstain'] for v in r['results'])
    def combine(group,keys):
        return {k:[sum(r['results'][i][k] for r in group) for i in range(5)] for k in keys}
    return dict(oracle=combine(oracle,('original','ordered','correct','derived','abstain')),
                predictions=combine(rows,('original','ordered','product','chosen')))


if __name__ == '__main__':
    goals = {}
    data = dict(goals=goals,tracking=motion(goals),questions=questions(goals),
                switches=switches(goals),courses=courses(goals),diagnostics=diagnostics())
    if sys.argv[1:]==['--print']:
        print(json.dumps(data,indent=2,sort_keys=True))
    else:
        assert data==read('summary')
        print('PT11AJ evidence and historical protection verified')
