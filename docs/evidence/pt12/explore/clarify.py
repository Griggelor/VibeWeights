"""One user demonstration chosen for disagreement. Separate response and retest."""
from pathlib import Path
import json
import sys
import judge
import language
import requests_panel as panel
import reserve
import router
import study as s
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent
NUM = [('2','2'),('12','9'),('17','23'),('16','8'),('4','12'),('10','10')]
TEXT = [('fog','mud'),('cow','garden'),('stamp','den'),('alpha','beta'),('sun','day'),('cape','shell')]


def challenge(bank,pool):
    models = [m for m in bank if m[0]==e.kind(pool[0])]
    return e.distinguish(models,pool,[])


def match(bank,x,y):
    fits = [m for m in bank if m[0]==e.kind(x) and e.infer(m,x)==y]
    return fits[0] if len(fits)==1 else None


def run():
    data = s.read()
    paths = {k:reserve.train(data,priority=flag) for k,flag in [('priority',True),('equal',False)]}
    answers = s.fresh([run['banks'][-1] for run in paths.values()])
    report = {}
    for key,path in paths.items():
        bank = path['banks'][-1]
        state = language.attach(path,True)
        rows = {}
        for mode in ('fixed','active','confirmed','binary','language','rephrase',*(str(j) for j in range(6))):
            count = dict(words=0,bits=0,right=0,wrong=0,blank=0,perfect=0)
            details = []
            examples = {d:[] for d in state['cells']}
            for i in s.TASKS:
                pool = NUM if i<8 else TEXT
                previous = {x for x,_ in s.context(i)}|set(judge.exam(i)+judge.checks(i))
                if previous.intersection(pool):
                    raise ValueError('reused question')
                x = pool[0] if mode=='fixed' else challenge(bank,pool)
                if mode.isdigit():
                    x = pool[int(mode)]
                if mode=='language':
                    found = router.choose(state,panel.TEST[i][1],x)
                elif mode=='binary':
                    found = router.choose(state,panel.TEST[i][0],x,guard=False)
                    if found:
                        count['bits'] += 1
                        if e.infer(found,x)!=judge.answer(i,x):
                            found = None
                else:
                    y = judge.answer(i,x)
                    count['words'] += 1
                    found = match(bank,x,y)
                    if found is not None and mode in ('confirmed','rephrase'):
                        measure = int if i<8 else len
                        second = next(v for v in pool if (measure(v[0])-measure(v[1]))*
                                      (measure(x[0])-measure(x[1]))<0 or v!=x and
                                      measure(x[0])==measure(x[1]))
                        count['bits'] += 1
                        if e.infer(found,second)!=judge.answer(i,second):
                            found = None
                    if found and mode=='rephrase':
                        examples[e.digest(found)].append(panel.TEST[i][0])
                details.append((i,found))
            if mode=='rephrase':
                # Verified initial request becomes practice. Second request is held out.
                from copy import deepcopy
                updated = deepcopy(state)
                for ident,labels in examples.items():
                    for text in labels:
                        features = router.terms(text)
                        updated['rows'].append([ident,features])
                        for feat in features:
                            updated['counts'][feat] = updated['counts'].get(feat,0)+1
                details = [(i,router.choose(updated,panel.TEST[i][1],judge.exam(i)[0])) for i in s.TASKS]
            per = []
            for i,m in details:
                if m is None:
                    count['blank'] += 36
                    per.append(None)
                    continue
                hits = sum(y==judge.answer(i,x) for x,y in zip(judge.exam(i),answers[e.digest(m)],strict=True))
                count['perfect'] += int(hits==36)
                count['right'] += hits
                count['wrong'] += 36-hits
                per.append(hits)
            rows[mode] = dict(count,per_task=per)
            print(key,mode,count['perfect'],count['wrong'],count['blank'])
        report[key] = rows
    return report


if __name__=='__main__':
    data = e.encode(run())+b'\n'
    path = ROOT/'clarify.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('result mismatch')
