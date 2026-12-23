"""Recompute the selection, pass criteria, resource counts and paired results."""
from statistics import mean
import json
import sys
import math
from discover11ap import SOURCE, DEST, SEEDS, counts, digest
from choice11ap import reconstruct

QUESTIONS = {16521:'012>12',16522:'0>03',17521:'2>12',17522:'0>04'}


def read(name,folder=DEST):
    return json.loads((folder/(name+'.json')).read_text())


def matches(rows,seed):
    return [v for v in rows if v['seed']==seed]


def one(rows,seed):
    value, = matches(rows,seed)
    return value


def close(a,b):
    return math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12)


def record(seed):
    life = one(read('life'),seed)
    core = one(read('core'),seed)
    assert core==one(read('core',SOURCE),seed) and core['text']==8704
    assert life['origin']==one(read('restart',SOURCE),seed)['original']
    assert len(set(life['seals']))==7 and life['reloaded']==life['seals'][-1]
    assert life['withdrawn']==life['altered']!=life['reloaded']
    rows = read('events'+str(seed))
    assert len(rows)==720 and digest(rows)==life['history'] and counts(rows)==life['goals']
    trace = reconstruct(seed,rows)
    assert sorted(trace['proposed'])==life['proposed']
    assert life['removed']==next(r['t'] for r in rows if r['action']=='ask')
    for r in rows:
        assert ('forecast' in r)==(r['action']!='pass')
        assert ('observed' in r)==('error' in r)==('null' in r)==(r['action']=='ask')
    goals = life['goals']
    key = min(goals,key=lambda k:(-goals[k][1],-goals[k][0],k))
    assert key==QUESTIONS[seed]
    conf = one(read('confirm'),seed)
    assert conf['state']==life['reloaded'] and conf['manifest'][0]==life['manifest']
    assert conf['steps']==goals[key][0] and conf['key']==key
    assert conf['dev']==144 and conf['exam']==360 and conf['resumed']>0
    controls = matches(read('control'),seed)
    comp = {v['name']:v for v in controls}
    expected = set('live cycle residual slow fixed mismatched basic random untrained calibrated recentered refit input raw constant'.split())
    if seed in (16521,17521):
        expected.add('persist')
    if seed==16521:
        expected.update(['arm','others'])
    assert len(comp)==len(controls) and set(comp)==expected
    for v in controls:
        assert v['key']==key and v['hits']['total']==360
        assert close(v['null'],comp['constant']['mse'])
        assert close(v['skill'],1-v['mse']/v['null'])
        assert close(v['mse'],mean(v['people'].values()))
        assert close(v['mse'],mean(g['mse'] for g in v['groups'].values()))
        assert close(v['null'],mean(g['null'] for g in v['groups'].values()))
    live = comp['live']
    better = {k:live['mse']<v['mse'] for k,v in comp.items() if k!='live'}
    must = ['constant']+(['persist'] if 'persist' in comp else [])
    passed = better['mismatched'] and all(better[k] and all(
        live['people'][p]<comp[k]['people'][p] for p in ('7','8')) for k in must)
    trajectory = matches(read('trajectory'),seed)
    by = {v['key']:v for v in trajectory}
    assert set(by)==set(goals) and len(trajectory)==len(goals)
    assert sum(r['cycle_steps'] for r in trajectory)==trace['live']['asks']
    for k,t in by.items():
        assert [t['steps'],len(t['shows'])]==goals[k]
        assert len(t['series'])==6 and t['updates']==[sum(r['key']==k and r['action']=='ask'
            for r in rows[:i]) for i in range(120,721,120)]
    for name,val in [('live',by[key]['series'][-1]),('cycle',by[key]['cycle']),
                     ('mismatched',by[key]['broken']),('recentered',by[key]['centered'])]:
        assert close(comp[name]['mse'],val)
    fork = matches(read('transfer'),seed)
    assert len(fork)==4 and {v['name'] for v in fork}==set(
        'kept_kept kept_reset reset_kept reset_reset'.split())
    paired = {}
    for branch in fork:
        assert set(branch['losses'])==set(by)
        assert sum(v[0] for v in branch['choices'].values())==branch['updates']<=360
        if branch['name']=='kept_kept':
            assert branch['history']==digest(rows[360:])
            assert all(close(t['series'][-1],branch['losses'][k]) for k,t in by.items())
        paired[branch['name']] = dict(mse=mean(branch['losses'].values()),asks=branch['updates'],
                                      chosen=branch['losses'][key])
    isolation = matches(read('isolate'),seed)
    assert len(isolation)==len(by) and {v['key'] for v in isolation}==set(by)
    for v in isolation:
        k = v['key']
        assert v['early']==by[k]['updates'][2] and v['early']+v['late']==by[k]['steps']
        assert close(v['keep'],by[k]['series'][-1]) and v['exam']==conf['manifest'][2]
        if v['early']==0:
            assert v['keep']==v['reset']
        assert set(v['readers'])==set('initial adapted base random ao raw'.split())
        if k==key:
            for a,b in [('initial',None),('adapted','refit'),('ao','input'),('raw','raw')]:
                if b:
                    assert close(comp[b]['mse'],v['readers'][a])
    early = [v for v in isolation if v['early']]
    matched = dict(prior=len(early),wins=sum(v['keep']<v['reset'] for v in early),
                   keep=mean(v['keep'] for v in early),reset=mean(v['reset'] for v in early),
                   hidden_wins=sum(v['readers']['adapted']<v['readers']['initial'] for v in isolation),
                   readers={k:mean(v['readers'][k] for v in isolation) for k in isolation[0]['readers']})
    return dict(seed=seed,key=key,choice=trace,matched=matched,confirmed=passed,
                both_inputs_help=(better['arm'] and better['others']) if seed==16521 else None,
                timing=live['mse']<live['unpaired'],better=better,fork=paired,
                selected={k:v['mse'] for k,v in comp.items()},
                all_goals=dict(n=len(by),beats_mean=sum(v['series'][-1]<v['null'] for v in trajectory),
                    beats_mismatch=sum(v['series'][-1]<v['broken'] for v in trajectory),
                    beats_cycle=sum(v['series'][-1]<v['cycle'] for v in trajectory),
                    centered_beats_mean=sum(v['centered']<v['null'] for v in trajectory),
                    mean_error=mean(v['series'][-1] for v in trajectory),
                    cycle_error=mean(v['cycle'] for v in trajectory),
                    null_error=mean(v['null'] for v in trajectory)))


def summary():
    for name in ('life','core','confirm','control','trajectory','transfer','isolate'):
        assert set(v['seed'] for v in read(name))==set(SEEDS)
    assert len(set(tuple(v['manifest']) for v in read('confirm')))==1
    pupils = [record(s) for s in SEEDS]
    return dict(pupils=pupils,confirmed=sum(v['confirmed'] for v in pupils),
        resources={k:sum(v['choice']['live'][k] for v in pupils) for k in ('asks','passes','shows')},
        fork={k:{m:mean(v['fork'][k][m] for v in pupils) for m in ('mse','asks','chosen')}
              for k in pupils[0]['fork']})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    data = summary()
    if sys.argv[1:]==['--write']:
        (DEST/'summary.json').write_text(json.dumps(data,sort_keys=True,allow_nan=False,indent=2)+'\n')
    assert data==read('summary')
    print('PT11AP verified',data['confirmed'],data['resources'])

