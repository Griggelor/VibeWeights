"""One independent word list, unchanged courses, audited detached routing."""
from pathlib import Path
import sys
import shutil
import subprocess
import tempfile
import exam
import fresh
import lessons
import novelty
import study as s
from vibeweights import forage12 as f

ROOT = Path(__file__).resolve().parent


def validate():
    blocked = {x for group in (exam.SEED,exam.AUDIT,exam.TEACH,exam.TEST)
               for rows in group.values() for x,_ in rows}
    blocked.update(v[1] for v in lessons.BANK.values())
    if set(fresh.TEST)!=set(s.TASKS):
        raise ValueError('bad tasks')
    for t,rows in fresh.TEST.items():
        if len(rows)!=24:
            raise ValueError('bad size')
        f.check_rows(rows,blocked)
        blocked.update(x for x,_ in rows)
        if [x for x,_ in exam.TEACH[t]]!=s.POOLS[t]:
            raise ValueError('wrong classroom')
        for d,k in [(exam.AUDIT,12),(exam.SEED,12),(exam.TEST,24)]:
            if len(d[t])!=k:
                raise ValueError('wrong split')


def independently_check(frozen,report):
    # Re-evaluate the exact combined decision inside a fresh stdlib process.
    code = """import json,sys
sys.path.insert(0,'.')
from forage12 import predict
items=json.load(sys.stdin)
def answer(row,x):
    old,a,b=[predict(row[k],x) for k in ('own','trial','rehearsal')]
    return old if a==b else a
print(json.dumps([[answer(row,x) for x in inputs] for row,inputs in items]))"""
    items = [[{k:row[k] for k in ('own','trial','rehearsal')},
              [x for x,_ in fresh.TEST[key.split('/')[0]]]] for key,row in frozen.items()]
    with tempfile.TemporaryDirectory() as work:
        shutil.copyfile(f.__file__,Path(work)/'forage12.py')
        p = subprocess.run([sys.executable,'-I','-S','-B','-W','error','-c',code],
                           cwd=work,input=f.encode(items),capture_output=True,check=True,timeout=60)
    import json
    for (key,row),answers in zip(frozen.items(),json.loads(p.stdout),strict=True):
        t = key.split('/')[0]
        before = {x for x,y in fresh.TEST[t] if f.predict(row['own'],x)==y}
        after = {x for (x,y),a in zip(fresh.TEST[t],answers,strict=True) if a==y}
        if report['records'][key]['novelty']!=dict(right=len(after),gain=len(after-before),loss=len(before-after)):
            raise ValueError('wrong cold routing')


def run():
    validate()
    hosts = s.source()
    frozen = novelty.freeze(hosts)
    # Only the assessment set changes. No loader, learner or rule is replaced.
    old = exam.TEST
    try:
        exam.TEST = fresh.TEST
        result = novelty.run(hosts)
    finally:
        exam.TEST = old
    if frozen!=novelty.freeze(hosts):
        raise ValueError('teaching changed')
    independently_check(frozen,result)
    return result


if __name__=='__main__':
    data = f.encode(run())+b'\n'
    path = ROOT/'confirmed.json'
    if sys.argv[1:]==['--record']:
        path.write_bytes(data)
    elif data!=path.read_bytes():
        raise ValueError('changed results')
