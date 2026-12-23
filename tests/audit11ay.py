"""Public cross-checks. Counts are predictions, not independent voices."""
from study11ay import json,HERE,SEEDS,STAGES,AX,require,LESSONS
from vibeweights.life11ay import BASE
import numpy as np


def audit():
    tokens=set()
    for seed in SEEDS:
        parent=json.loads((AX/'work'/f'{seed}-free-work-4096.json').read_text())
        for mode in ('free','cycle'):
            r=json.loads((HERE/f'{seed}-{mode}.json').read_text())
            require((r['seed'],r['parent'],r['mode'])==(seed,parent['token'],mode),'lineage')
            for n,z in zip(STAGES,r['stages'],strict=True):
                require(sum(z['visits'].values())==z['step']==n and set(z['visits'])==set(BASE),'agenda')
                require(z['size']==292+len(z['discoveries']),'growth')
                require(z['token'] not in tokens and z['token']!=z['next'],'duplicate')
                tokens.add(z['token'])
                require(z['work'][0]==4096+z['visits']['Werkstatt'],'work')
                for k,clips in [('unseen',500),('familiar',250)]:
                    a=z['score'][k]
                    tab=np.array(a['audio_confusion'])
                    require(tab.shape==(10,10) and (tab.sum(1)==clips//10).all(),'distribution')
                    require(a['n_audio']==clips and tab.trace()==a['audio'],'speech')
                    require(a['n']==clips*81//10 and a['joint']<=a['n'],'trips')
                    if n:
                        require(a['ideal']==a['n'],'distance')
            require(len(z['discoveries'])==len(LESSONS),'discovery')
            require(r['protected']==r['stages'][0]['score']['language'],'retained')
    movie=json.loads((HERE/'movie.json').read_text())
    for seed in SEEDS:
        a=movie['students'][str(seed)]
        require((np.array(a['time'])*a['speed']==a['answer']).all(),'film')
    for key in ('personal','voice'):
        for entry in json.loads((HERE/f'{key}.json').read_text()).values():
            for e in entry.values():
                require([e[k][0] for k in ('six','others','familiar')]==[49,450,250],'voice split')
    print('PT11AY verified',len(tokens),'distinct checkpoints')


if __name__=='__main__':
    audit()
