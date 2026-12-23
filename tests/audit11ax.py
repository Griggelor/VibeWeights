"""Accounting and split checks without private weights or media."""
from itertools import combinations
import re
from material11ax import HERE,AW,SEEDS,TASKS,EXTRA,require,json,np
from dialog11aw import QUERIES


def read(key,folder=HERE):
    return json.loads((folder/(key+'.json')).read_text())


def audit():
    def norm(t):
        return ' '.join(re.findall('[a-zäöüß]+',t.casefold()))
    sets=[{norm(t) for _,a,b,_ in TASKS for t in a+b}|set(map(norm,QUERIES))]
    for key,n in [('lessons',6),('a',3),('b',3)]:
        obj=read(key)
        require(set(obj)=={k[0] for k in TASKS} and all(len(v)==n for v in obj.values()),'titles')
        sets.append({norm(t) for v in obj.values() for t in v})
        require(len(sets[-1])==30*n,'duplicate')
    require(all(not a&b for a,b in combinations(sets,2)),'leak')
    tokens=set()
    for i,seed in enumerate(SEEDS):
        dialog=read(f'dialog{seed}',AW)
        free=read(f'{seed}-free-16384')
        for mode in ('free','cycle'):
            r=read(f'{seed}-{mode}-16384')
            require(r['parent']==dialog['extended'] and r['mode']==mode and r['seed']==seed,'lineage')
            require(r['t']==sum(r['visits'].values())==16384 and len(r['trace'])==16,'time')
            require(r['nphrases']==180 and r['learned']==276,'lessons')
            for k,(h,n) in r['hits'].items():
                require(0<=h<=n==r['visits']['ax/'+k]*(1 if k=='Wechsel' else 64),'exposure')
            require(set(r['expressions'])==set(EXTRA),'coverage')
            for name in EXTRA:
                require(r['exam'][name][1]==1536,'rule')
            w=read(f'work/{seed}-{mode}-work-4096')
            require(w['parent']==free['token'] and w['seed']==seed and w['mode']==mode,'workshop parent')
            require(sum(w['visits'].values())==w['effort'][0]==4096,'workshop time')
            require(w['before']==read(f'work/{seed}-free-work-4096')['before'],'starting point')
            for c in (r,w):
                require(c['token'] not in tokens and c['next']!=c['token'],'independence')
                tokens.add(c['token'])
        c=read('contrast'+str(seed))
        require(c['parent']==free['token'] and c['language']['trained-1-1']==free['exam']['kernel'],'contrast')
        for key in ('raw','pooled'):
            table=c[key]
            require(table['random']['all'][2]==table['active']['all'][2],'matching')
            for method,d in table.items():
                require(d['all'][0]==4096 and np.array_equal(d['all'],np.sum([d[k] for k in ('first','switch','settled')],0)),'events')
        a=read('value')[i]
        require(a['learn']['all'][2]==a['random']['all'][2],'cost')
        v=read('review')[str(seed)]
        require(len(v['legacy'])==12 and set(v['legacy'].values())=={1536},'old notes')
        for p in (read('pages')[str(seed)],v['fixed'],v['mixed']):
            require(p['all']['n']==6480,'page size')
            for key,n in p['all'].items():
                for group in (p['digits'],p['style'],p['per_task'].values()):
                    require(n==sum(t[key] for t in group),'subtotal')
        require(read('retention')[str(seed)]['before']==read(f'{seed}-free-16384',AW)['exam']['all'],'retention')
    board=read('board')
    ann=read('annotations')
    require(board['frames']==ann['frames'] and board['train']+board['test']==len(ann['labels'])-ann['labels'].count(-1),'labels')
    for j,key in enumerate(board['order']):
        cnt=[0]*4
        for n,t,y,*pred in board['items']:
            require(n%4==0,'test split')
            cnt[y*2+pred[j]]+=1
        require(cnt==board['all'][key][:4],'confusion')
    print('PT11AX verified',len(tokens),'distinct checkpoints')


if __name__=='__main__':
    audit()
