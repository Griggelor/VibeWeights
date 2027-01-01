"""A second teacher panel bound to the methods chosen before its capture."""
import json
from pathlib import Path
import sys
import study as s
import active
import stream
import challenge
from vibeweights import growth12 as g

ROOT = Path(__file__).resolve().parent/'challenge'


def truth(i,x):
    oak,pine,ash,elm,birch,willow = map(int,x)
    return (pine*(1-elm), ash^willow, int(birch+pine+elm>=2), elm if oak else pine)[i]


def run(hosts):
    teach,extra,exam = challenge.split()
    if len(set(teach+extra+exam))!=64:
        raise ValueError('bad split')
    ranks = {}
    weights = {}
    for i in range(4):
        lines = [obj['deltas'][i*24:i*24+24] for obj in hosts.values()]
        plans = {'local':[], 'four':lines, 'shifted':[v[5:]+v[:5] for v in lines],
                 **{k:[x] for k,x in zip(hosts,lines,strict=True)}}
        for name in [*plans,'stream','blind_stream','shift_stream']:
            seen = set()
            def ask(x):
                if x in exam or x in seen or x not in teach+extra:
                    raise ValueError('invalid feedback')
                seen.add(x)
                return truth(i,x)
            if name.endswith('stream'):
                values = (lines if name=='stream' else plans['shifted'] if name=='shift_stream'
                          else [None]*len(lines))
                path = list(stream.replay(teach,extra,zip(hosts,values,strict=True),ask))
                stages = [row['child'] for row in path]
                counts = [len(row['labels']) for row in path]
            else:
                trial = active.learn(teach,extra,plans[name],ask)
                steps = [trial['initial']]+[r['head'] for r in trial['trace']]
                stages = [steps[min(n,len(steps)-1)] for n in (2,4,6,8)]
                counts = [min(n,len(steps)-1) for n in (2,4,6,8)]
            if len(stages)!=4:
                raise ValueError('empty class')
            ranks.setdefault(name,[]).append((stages,counts))
            for w in stages:
                if w:
                    weights[g.digest(w)] = w
    cold = s.evaluate_later(weights,exam)
    result = {}
    for name,runs in ranks.items():
        scores = []
        for n in range(4):
            hits = []
            blanks = cost = 0
            for i,(stages,counts) in enumerate(runs):
                cost += counts[n]
                preds = cold.get(g.digest(stages[n]),[None]*len(exam))
                blanks += preds.count(None)
                hits.append(sum(y==truth(i,x) for x,y in zip(exam,preds,strict=True)))
            scores.append(dict(tasks=hits,right=sum(hits),wrong=128-sum(hits)-blanks,blank=blanks,bits=cost))
        result[name] = scores
        print(name,[r['right'] for r in scores],scores[-1])
    return result


def read_hosts():
    hosts = {}
    for name in s.SOURCES:
        data = (ROOT/(name+'.json')).read_bytes()
        if g.sha256(data).hexdigest()!=json.loads((ROOT/'captures.json').read_bytes())[name]:
            raise ValueError('changed file')
        obj = json.loads(data)
        if (obj['questions']!=challenge.signature() or obj['name']!=name or len(obj['deltas'])!=96 or
                obj['meta']['sha256']!=s.read(name)['meta']['sha256']):
            raise ValueError('changed observations')
        hosts[name] = obj
    return hosts


if __name__=='__main__':
    raw = g.encode(run(read_hosts()))+b'\n'
    path = ROOT/'result.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(raw)
    elif raw!=path.read_bytes():
        raise ValueError('different replay')
