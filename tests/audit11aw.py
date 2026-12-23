import json
from worksheet11aw import HERE,AV,SEEDS,STEPS,require
from paper11aw import TASKS,OLD


def read(name,folder=HERE):
    return json.loads((folder/(name+'.json')).read_text())


def audit():
    tokens=set()
    for seed in SEEDS:
        parent=read(f'{seed}-credit-40960',AV)['token']
        base=read(f'{seed}-free-{STEPS}')
        for k,t in [('free',STEPS),('timing',STEPS),('broken',2048)]:
            run=read(f'{seed}-{k}-{t}')
            require((run['mode'],run['parent'],run['seed'])==(k,parent,seed),'lineage')
            require(run['source']==read('leaves') and run['token'] not in tokens,'source')
            tokens.add(run['token'])
            require(sum(run['visits'].values())==run['t']==t,'time')
            require(run['track'][0]==(t-run['visits']['hands'])*64,'places')
            if k=='timing':
                require(base['visits']==run['visits'],'matched timing')
            for e in [run['exam']]+([run['prefix']] if k=='free' else []):
                a=e['all']
                require(a['n']==23040 and 0<=a['questions']<=a['n']//8,'budget')
                require(a['first']+a['fixed']-a['harmed']==a['asked'],'questions')
                for name,count in a.items():
                    require(count==e['old'][name]+e['new'][name],'split')
                    require(count==sum(r[name] for rows in e['per_task'].values() for r in rows),'totals')
                require(set(e['groups'])=={n for n,*_ in TASKS[OLD:]},'new families')
        retention=read('retention'+str(seed))
        require(retention['free']==retention['timing'],'different reader')
        dialog=read('dialog'+str(seed))
        require(dialog['parent']==base['token'] and len(dialog['lesson'])==12,'dialog')
        require(dialog['extended'] not in tokens and dialog['n']==7680,'test')
        tokens.add(dialog['extended'])
    print('PT11AW verified',len(tokens),'distinct endpoints.')


if __name__=='__main__':
    audit()
