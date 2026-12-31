"""Class correspondence, correctness and intervening harm without raw texts."""
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent


def read(key):
    return json.loads((HERE/(key+'.json')).read_bytes())['schools']


def compare(arms,primary):
    totals = {}
    for key in arms[0]:
        x = [r[key]['hits'] for r in arms]
        deltas = [r[primary]['hits']-r[key]['hits'] for r in arms]
        totals[key] = (sum(x),sum(d>0 for d in deltas),sum(d<0 for d in deltas))
    return totals


def closed(name):
    schools = read(name)
    primary = 'optimal' if name=='js' else 'mutual'
    for k in range(3):
        cases = [r['cases'][k] for r in schools]
        for stage in ['before','after']:
            arms = [c[stage]['scores'] for c in cases]
            print(name,k,stage,compare(arms,primary))
            if name=='js':
                links = {}
                for doc,c in zip(schools,cases,strict=True):
                    for key,maps in c[stage]['assign'].items():
                        for j,slots in enumerate(maps):
                            original = list(range(77))
                            shifted = Random(f"js-order-{doc['seed']}-{j}").sample(original,c['shift'])
                            for a,b in zip(shifted,shifted[1:]+shifted[:1]):
                                original[a] = b
                            links[key] = links.get(key,0)+sum(slot>=0 and original[slot]==i
                                                            for i,slot in enumerate(slots))
                print('matched',links)
        print('withdrawal', {key:sum(c[key]['hits'] for c in cases)
                              for key in ('single','other','none') if key in cases[0]})


def partial(name):
    schools = read(name)
    for dataset in ('bank','clinc'):
        group = [s for s in schools if s['dataset']==dataset]
        print(name,dataset,'thresholds',*[s['threshold'] for s in group])
        for mode in group[0]['cases']:
            cases = [r['cases'][mode] for r in group]
            scores = [c['scores'] for c in cases]
            print(mode,compare(scores,'learned' if name=='ju' else 'adaptive'))
            if name=='ju':
                used = right = 0
                for c in cases:
                    p = c['assign']
                    for seen,true in zip(p['learned'],p['oracle'],strict=True):
                        used += sum(i>=0 for i in seen)
                        right += sum(i>=0 and i==j for i,j in zip(seen,true,strict=True))
                print('assigned/correct/single',used,right,sum(c['single']['hits'] for c in cases))
            else:
                print('accepted sources, used rows, correct', {k:(sum(sum(s[k]['keep']) for s in scores),
                    sum(s[k]['used'] for s in scores),sum(s[k]['right'] for s in scores)) for k in scores[0]})
            print('changes',[(key,sum(s['learned'][key] for s in scores)) for key in ('gain','loss')])


if __name__=='__main__':
    for key in ('jo','js'):
        closed(key)
    for key in ('ju','jw'):
        partial(key)
