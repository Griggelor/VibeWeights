"""Read-only invariants for the published primary and secondary branches."""
import json
from ground11av import HERE, EVIDENCE, SEEDS, TOPICS, STEPS, require
from boards11av import BY_NAME, UNSEEN, prompts, combinations
from continue11av import EXTEND, MORE


def audit():
    x,y=combinations()
    require(len(set(map(tuple,x))|set(map(tuple,y)))==len(x)+len(y)==6561,'split')
    require(not set(BY_NAME)&set(MORE) and not set(UNSEEN)&set(MORE),'family overlap')
    require(not {t for k in BY_NAME for t in prompts(k,True)}&
            {t for k in BY_NAME for t in prompts(k,False)},'prompts')
    data=json.loads((HERE/'aligned.json').read_text())
    clips=data['samples']
    test={i for i,(l,t,k) in enumerate(clips) if l%4==0}
    require(len(test)==112 and len(clips)==393,'scenes changed')
    keys=set()
    for seed in SEEDS:
        parent=json.loads((EVIDENCE/f'line{seed}.json').read_text())['check'][0]['token']
        more=json.loads((EVIDENCE/f'further{seed}.json').read_text())
        require(more['parent']==parent,'previous reader')
        for mode in ('free','cycle','regular','credit'):
            follow=mode in ('regular','credit')
            t=STEPS+(EXTEND if follow else 0)
            r=json.loads((HERE/f'{seed}-{mode}-{t}.json').read_text())
            require(r['seed']==seed and r['mode']==mode and r['token'] not in keys,'endpoint')
            keys.add(r['token'])
            if mode=='free':
                primary=r['token']
            if follow:
                require(r['parent']==primary and r['steps']==EXTEND,'continuation')
                require(set(r['end']['additional'])==set(MORE),'new tasks')
            else:
                require(r['lineage']==[parent,more['token']],'lineage')
                require([m['t'] for m in r['marks']]==[0,2048,8192,16384],'marks')
            e=r['end']
            require(e['t']==t==sum(e['topics'].values()),'budget')
            require(e['topics']['hands']==e['school']['reading'],'reader visits')
            require(set(e['topics'])==set(TOPICS).union(MORE if follow else []),'choices')
            require(set(e['school']['rows'])==set(BY_NAME) and set(e['novel'])==set(UNSEEN),'test')
            for row in e['school']['rows'].values():
                require(0<=row['new']==sum(row['per_phrase'])<=row['n']==512,'language')
            tests=e['lectures']['tests']
            require({v['i'] for v in tests}==test and len(tests)==len(test),'clip split')
            for v in tests:
                require(clips[v['i']][::2]==[v['lecture'],v['task']],'scene')
    print('PT11AV: 16 distinct states and all group, lineage and budget checks passed.')


if __name__=='__main__':
    audit()
