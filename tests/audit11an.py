"""Recompute the prespecified decisions, budgets and causal checks from archived logs."""
from collections import Counter
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import mean
import sys

BASE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
DATA = BASE/'autonomy11an'
ROOTS = (16521,16522,17521,17522)
RECIPIENTS = tuple(range(31000,31008))


def read(name,folder=DATA):
    return json.loads((folder/(name+'.json')).read_text())


def digest(data):
    raw = json.dumps(data,allow_nan=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(raw.encode()).hexdigest()


def validate_sources():
    a,b = (read('sources')[k] for k in ('first','second'))
    assert a['stage']==0 and b['stage']==1 and a['photos']!=b['photos']
    assert a['digest']!=b['digest'] and a['archive_sha256']==b['archive_sha256']
    assert set(a['activity_classes']).isdisjoint(b['activity_classes'])
    assert len(set(b['image_classes'])-set(a['image_classes']))==4
    for v in (a,b):
        assert v['subjects']==[[1,2,3,4],[5,6],[5,6],[7,8]]
        assert v['sizes']==[[n]*3 for n in (384,48,96,192)]
        assert len(set(sum(v['segments'],[])))==32
    return a,b


def validate_history(seed,live,proof=None):
    rows = read('events'+str(seed))
    n = live['turns']
    assert [r['t'] for r in rows]==list(range(n))
    if proof:
        assert digest(rows)==proof['history']
        first = next(r for r in rows if r['ids'])
        assert proof['removed']==[first['c'],first['ids'][0]] and first['t']==proof['time']
        assert proof['original']==proof['reloaded']!=proof['withdrawn']==proof['altered']
        assert proof['censored_history']!=proof['history'] and proof['restarts']==3
    assert digest([(r['c'],r['ids']) for r in rows])==live['schedule']
    for c in range(3):
        bought = [j for r in rows if r['c']==c for j in r['ids']]
        assert len(set(bought))==len(bought)==live['confirmed'][c]
        assert all(96<=i<384 for i in bought)
        assert sum(r['c']==c for r in rows)==live['subjects'][c]
    # Reconstruct each forecast from older monitor observations only.
    last = [[0.]*3 for _ in range(3)]
    estimate = [[0.]*3 for _ in range(3)]
    noise = [[.02]*3 for _ in range(3)]
    for r in rows:
        c = r['c']
        assert r['steps']+len(r['ids'])==8 and len(r['ids']) in (0,4)
        assert 0<=r['program']<live['programs'] and -1<=r['later']<=1
        assert last[c]==r['prior']
        changed = 0
        for j in range(3):
            assert isclose(r['predicted'][j],estimate[c][j],abs_tol=1e-12)
            innovation = r['monitor'][j]-estimate[c][j]
            jump = abs(innovation)>2*noise[c][j]
            estimate[c][j] += (.65 if jump else .22)*innovation
            noise[c][j] += .2*(abs(innovation)-noise[c][j])
            changed += jump
        assert changed==r['changes']
        last[c] = r['monitor']
    return rows


def protected(root,live):
    core = next(v for v in read('core') if v['root']==root)
    assert core['protection']==read('course'+str(root),BASE/'experience11am')['protection']
    assert core['text']==8704
    method = read('method'+str(root))
    assert set(method)=={'gram','rhs','programs','uses','returns'}
    assert digest(method)==live['outgoing']
    proof = next(v for v in read('proof') if v['root']==root)
    rows = validate_history(root,live,proof)
    assert len(method['programs'])==live['programs'] and method['programs'][0]==[]
    for j,(count,value) in enumerate(zip(method['uses'],method['returns'],strict=True)):
        rewards = [r['later'] for r in rows if r['program']==j]
        assert count==len(rewards) and isclose(sum(rewards),value,abs_tol=1e-12)
    assert sum(method['uses'])==144
    blocks = [r for r in read('exam') if r['root']==root]
    assert [r['start'] for r in blocks]==[0,36,72,108]
    assert all(r['history']==proof['history'] for r in blocks)
    for r,exam in zip(rows,[x for b in blocks for x in b['observed']],strict=True):
        r['exam'] = exam
    return rows


def forecast(rows):
    result = {}
    for value in ('observed','monitor','exam'):
        groups = {}
        for label,subset in [('first',lambda t:t<48),('changed',lambda t:t>=48),
                             ('second',lambda t:48<=t<96),('third',lambda t:t>=96),
                             ('onset',lambda t:t>=48 and t%48<6),
                             ('later',lambda t:t>=48 and t%48>=6)]:
            samples = [(r,j) for r in rows if subset(r['t']) for j in range(3) if j!=r['c']]
            groups[label] = {k:mean((r[value][j]-(r[k][j] if k else 0))**2 for r,j in samples)
                             for k in ('predicted','prior',None)}
            groups[label]['zero'] = groups[label].pop(None)
            groups[label]['n'] = len(samples)
        result[value] = groups
    return result


def compare(seeds,table,modes):
    report = {}
    for mode in modes:
        rr = [table[s,mode] for s in seeds]
        paired = [mean(q['late'])-mean(table[q['seed'],'live']['late']) for q in rr]
        report[mode] = dict(late=mean(mean(v['late']) for v in rr),
                            subjects=[mean(q['late'][j] for q in rr) for j in range(3)],
                            hits=sum(sum(v['retained']) for v in rr),
                            application=sum(sum(v['application']) for v in rr),
                            curve=[mean(mean(v['loss'][j]) for v in rr) for j in range(7)],
                            per_seed=[mean(v['late']) for v in rr],difference=paired,
                            wins_for_live=sum(d>0 for d in paired),
                            purchased=sum(sum(v['confirmed']) for v in rr),
                            steps=sum(v['steps'] for v in rr),
                            choices=[sum(v['subjects'][j] for v in rr) for j in range(3)])
    return report


def specialists():
    rows = read('expansion')
    out = Counter()
    assert [v['root'] for v in rows]==list(ROOTS)
    for v in rows:
        assert v['rollback_exact']
        assert v['costs']['dream_steps']==72*int(v['expansion_accepted'])
        for k,field in [('expanded','expansion_accepted'),('dream','dream_accepted')]:
            diff = [u['correct']-b['correct'] for u,b in zip(v['monitor'][k],v['monitor']['before'])]
            assert (min(diff)>=0 and sum(diff)>0)==v[field]
            out[field] += int(v[field])
        for j,t in enumerate(v['test']['transitions']):
            assert t['prior_correct']==v['test']['before'][j]['correct']
            assert t['prior_correct']+t['new_wins']-t['expanded_lost_prior']==v['test']['expanded'][j]['correct']
            assert 0<=t['dream_retained_new']<=t['new_wins']
            if v['expansion_accepted']:
                out.update(t)
        if v['dream_accepted']:
            out['preserved'] += int(all(t['dream_lost_prior']==0 and t['dream_retained_new']==t['new_wins']
                                        for t in v['test']['transitions']))
    return dict(out)


def stability(table):
    records = read('stable')
    paired = {(v['seed'],v['mode']):v for v in records}
    assert len(records)==len(paired)==68
    out = {}
    for group,seeds in (('source',ROOTS),('recipients',RECIPIENTS)):
        modes = ['original','identical_inputs','live','cycle','weak']
        if group=='recipients':
            modes.append('cold')
        report = {}
        for seed in seeds:
            original = table[seed,'live']
            replay = paired[seed,'original']
            assert all(original[k]==replay[k] for k in ('loss','hits','late','retained','application'))
            assert replay['history']==digest(read('events'+str(seed)))
            for mode in modes:
                r = paired[seed,mode]
                assert r['manifest']==original['manifest'] and r['history']==replay['history']
                assert r['loss'][:3]==table[seed,'live' if mode in ('original','identical_inputs') else mode]['loss'][:3]
        for mode in modes:
            block = [paired[seed,mode] for seed in seeds]
            report[mode] = dict(late=mean(mean(v['late']) for v in block),
                                per_seed=[mean(v['late']) for v in block],
                                correct=sum(sum(v['retained']) for v in block),
                                curve=[mean(mean(v['loss'][j]) for v in block) for j in range(7)])
        out[group] = report
    return out


def concentration(table):
    result = {}
    for seed in ROOTS+RECIPIENTS:
        raw = read('events'+str(seed))
        live = table[seed,'live']
        per = len(raw)//3
        thirds = [sum(len(r['ids']) for r in raw[j:j+per]) for j in range(0,len(raw),per)]
        latest = [max([r['t'] for r in raw if r['c']==j]+[-1]) for j in range(3)]
        result[str(seed)] = dict(subjects=live['subjects'],answers=live['confirmed'],per_third=thirds,
                                 since_last_focus=[len(raw)-1-j for j in latest])
    return result



def age_effects(table):
    rows = read('age')
    paired = {(r['seed'],r['mode']):r for r in rows}
    assert len(paired)==len(rows)==16
    out = {}
    for group,seeds in (('source',ROOTS),('additional',range(32000,32004))):
        for i,s in enumerate(seeds):
            a,b = paired[s,'linear'],paired[s,'bounded']
            assert a['loss'][0]==b['loss'][0]
            assert a['root']==b['root']==ROOTS[i]
            assert a['manifest']==b['manifest']==table[ROOTS[i],'live']['manifest']
            for r in (a,b):
                assert sum(r['subjects'])==144 and all(q%4==0 and 0<=q<=288 for q in r['bought'])
                assert all(0<=j<=k<=144 for j,k in zip(r['terminal'],r['longest'],strict=True))
            if group=='source':
                assert a['history']==digest(read('events'+str(s)))
                assert a['late']==table[s,'live']['late']
        out[group] = {}
        for mode in ('linear','bounded'):
            samples = [paired[s,mode] for s in seeds]
            out[group][mode] = dict(late=mean(mean(r['late']) for r in samples),
                                    peak=[max(r['subjects']) for r in samples],
                                    longest=[max(r['longest']) for r in samples],
                                    hits=sum(sum(r['retained']) for r in samples),
                                    per_seed=[mean(r['late']) for r in samples])
        out[group]['wins'] = sum(mean(paired[s,'bounded']['late'])<mean(paired[s,'linear']['late'])
                                 for s in seeds)
    return out



def summary():
    sources = validate_sources()
    records = read('result')
    table = {(v['seed'],v['mode']):v for v in records}
    assert len(records)==len(table)==56
    source = ('live','cycle','weak','matched','immediate','blind')
    target = ('live','cycle','weak','cold')
    all_rows = []
    for seed in ROOTS+RECIPIENTS:
        stage = int(seed in RECIPIENTS)
        root = ROOTS[(seed-31000)//2] if stage else seed
        n = 96 if stage else 144
        live = table[seed,'live']
        for k in target if stage else source:
            q = table[seed,k]
            assert q['stage']==stage and q['root']==root and q['turns']==n
            assert q['manifest']==sources[stage]['digest']
            assert q['steps']+sum(q['confirmed'])==12*n and sum(q['subjects'])==n
            assert q['loss'][0]==live['loss'][0] and len(q['loss'])==7
            assert len(q['late'])==3 and all(0<=v<=192 for v in q['application']+q['retained'])
            assert q['incoming']==(table[root,'live']['outgoing'] if k=='live' and stage else None)
        if not stage:
            assert table[seed,'matched']['schedule']==live['schedule']
            all_rows.extend(protected(seed,live))
        else:
            validate_history(seed,live)
    for v in read('fixed'):
        s = v['seed']
        cycle = table[s,'cycle']
        assert cycle['schedule']==v['schedule'] and cycle['manifest']==v['manifest']
        assert cycle['loss'][0]==v['loss'][0]
        table[s,'cyclic_am'] = dict(cycle,**v)
    a = compare(ROOTS,table,source+('cyclic_am',))
    b = compare(RECIPIENTS,table,target+('cyclic_am',))
    forecasts = forecast(all_rows)
    mse = forecasts['observed']['changed']
    live = a['live']['late']
    goals = dict(lifetime=live<min(a[k]['late'] for k in ('cycle','weak')),
                 transfer=b['cold']['wins_for_live']>=5 and b['live']['late']<b['cold']['late'],
                 observation=mse['predicted']<min(mse['zero'],mse['prior']) and live<a['blind']['late'],
                 methods=live<min(a[k]['late'] for k in ('matched','immediate')))
    usage = [Counter(r['program'] for r in all_rows[j:j+144]) for j in range(0,len(all_rows),144)]
    return dict(source=a,recipients=b,forecasts=forecasts,goals=goals,specialists=specialists(),
                stability=stability(table),concentration=concentration(table),age=age_effects(table),
                variants=[len(u)-int(0 in u) for u in usage],
                reused=[sum(j!=0 and n>1 for j,n in u.items()) for u in usage])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    result = summary()
    if sys.argv[1:]==['--write']:
        (DATA/'summary.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    assert result==read('summary')
    print('PT11AN verified',result['goals'])
