"""Attach descriptions only after acquisition and evaluate on unseen requests."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

import judge
import prompts
import requests_panel as panel
import reserve
import router
import study as s
from vibeweights import explore12 as e

ROOT = Path(__file__).resolve().parent


def attach(run,more):
    bindings = {e.digest(m):i for i,m in zip(s.OLD,e.seed(),strict=True)}
    for row in run['events']:
        if row['status']=='learned':
            bindings[row['candidate']] = row['task']
    descriptions = {k:[prompts.LESSONS[i][0]]+(panel.TRAIN[i] if more else [])
                    for k,i in bindings.items()}
    return router.build(run['banks'][-1],descriptions)


def cold(routes,queries):
    code = """import json,sys
sys.path.insert(0,'.')
import router
from vibeweights import explore12 as e
states,queries=json.load(sys.stdin)
def run(state,guard,request,inputs):
    cell = router.choose(state,request,inputs[0],guard=guard)
    return None if cell is None else [e.infer(cell,x) for x in inputs]
if any(k in sys.modules for k in ('judge','study','prompts','requests_panel','torch','numpy')):
    raise ValueError('unexpected helper')
print(json.dumps({tag:[run(state,guard,*q) for q in queries]
                  for tag,(state,guard) in states.items()}))"""
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)/'vibeweights'
        path.mkdir()
        (path/'__init__.py').write_text('')
        for mod in (e,e.splice12):
            shutil.copyfile(mod.__file__,path/Path(mod.__file__).name)
        shutil.copyfile(router.__file__,Path(work)/'router.py')
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],cwd=work,
                           input=e.encode([routes,queries]),capture_output=True,check=True,timeout=60)
    return json.loads(p.stdout)


def run():
    data = s.read()
    routes = {}
    for key,priority in [('priority',True),('equal',False)]:
        path = reserve.train(data,priority=priority)
        for more in (False,True):
            state = attach(path,more)
            for guard in (False,True):
                routes[f'{key}/{int(more)}/{int(guard)}'] = state,guard
    inputs = [(i,q) for i in s.TASKS for q in panel.TEST[i]]
    trained = {q for i in s.TASKS for q in panel.TRAIN[i]+[prompts.LESSONS[i][0]]}
    if len(set(q for _,q in inputs)-trained)!=28:
        raise ValueError('reused instruction')
    answers = cold(routes,[(q,judge.exam(i)) for i,q in inputs])
    report = {}
    for key,outputs in answers.items():
        scores = []
        for (i,_),p in zip(inputs,outputs,strict=True):
            scores.append(None if p is None else sum(v==judge.answer(i,x) for v,x in
                                                      zip(p,judge.exam(i),strict=True)))
        right = sum(v or 0 for v in scores)
        blank = scores.count(None)*36
        report[key] = dict(per_request=scores,right=right,wrong=1008-right-blank,blank=blank,
                           perfect=scores.count(36),old=sum(v==36 for (i,_),v in
                           zip(inputs,scores,strict=True) if i in s.OLD))
        print(key,report[key])
    return report,routes['priority/1/1'][0]


if __name__=='__main__':
    report,student = run()
    for name,obj in [('language',report),('routed',student)]:
        raw = e.encode(obj)+b'\n'
        path = ROOT/(name+'.json')
        if sys.argv[1:]==['--record']:
            path.write_bytes(raw)
        elif path.read_bytes()!=raw:
            raise ValueError('result mismatch')
