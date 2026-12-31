"""Paired utility of frozen KR choices in held-out schools."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys


METHODS = ('own','quarter','half','kd','mutual','full','single','project')
SELECTORS = ('learned','age','blind')
SCHOOLS = range(28300,28316)
MODES = ('all','half','none','fall','rise')


def read(folder):
    raw = (folder/'ks.json').read_bytes()
    source = json.loads(raw)
    if (source['schema'] != 'vw-holdout-1' or type(source['published']) is not int
            or source['published'] != 0 or source['kr'] != sha256((folder/'kr.json').read_bytes()).hexdigest()):
        raise ValueError('incompatible KS record')
    orders = product(SCHOOLS,range(12),MODES[:3])
    table = {}
    for key,row in zip(orders,source['rows'],strict=True):
        seed,t,mode = key
        if ((row['seed'],row['t'],row['mode']) != key or len(row['effects']) != len(METHODS)
                or len(row['picks']) != 6 or len(row['heads']) != 8
                or any(type(i) is not int or not 0<=i<8 for i in row['picks'])
                or any(type(v) is not int or not 0<=v<=16 for a in row['effects'] for v in a)
                or type(row['own']) is not int or not 0<=row['own']<=16
                or row['effects'][0] != [0,0]
                or any(r>16-row['own'] or h>row['own'] for r,h in row['effects'])):
            raise ValueError('bad KS row')
        if mode!='all' and (table[seed,t,'all']['own']!=row['own']
                or table[seed,t,'all']['heads'][0]!=row['heads'][0]):
            raise ValueError('changed local reference')
        table[key] = row
    return table


def stream(table, seed, mode):
    if mode not in MODES:
        raise ValueError('unknown stream')
    cases = dict(rise=['none','all'],fall=['all','none']).get(mode,[mode,mode])
    return [table[seed,t,cases[t//6]] for t in range(12)]


def tally(rows,price):
    scores = Counter()
    for r in rows:
        for i,k in enumerate((*METHODS,*SELECTORS)):
            sel = i if i<8 else r['picks'][(0 if price==1 else 3)+i-8]
            rep,harm = r['effects'][sel]
            scores[k,'repairs'] += rep
            scores[k,'harms'] += harm
            scores[k,'right'] += r['own']+rep-harm
            scores[k,r['seed']] += rep-price*harm
            scores[k,'changed'] += r['heads'][sel]!=r['heads'][0]
            scores[k,'uses',sel] += 1
    return scores


def report(folder):
    table = read(folder)
    for mode in ('balanced',*MODES):
        rows = list(table.values()) if mode=='balanced' else [
            r for seed in SCHOOLS for r in stream(table,seed,mode)]
        for p in (1,4):
            scores = tally(rows,p)
            print(mode,p,'n',len(rows)*16,'right R H gain actual_changes | learned minus method W L rest')
            for k in (*SELECTORS,*METHODS):
                d = [scores['learned',s]-scores[k,s] for s in SCHOOLS]
                gain = sum(scores[k,s] for s in SCHOOLS)
                print(k,*(scores[k,n] for n in ('right','repairs','harms')),gain,scores[k,'changed'],
                      '|',sum(d),sum(x>0 for x in d),sum(x<0 for x in d),sum(sorted(d)[:-2]))
                if k=='learned':
                    print('gains',[scores[k,s] for s in SCHOOLS])
                    print('picks',[scores[k,'uses',j] for j in range(len(METHODS))])


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
