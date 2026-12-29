"""Pay for suspect EK anchors within the existing local word budget."""
from dataclasses import astuple
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__=='__main__' and sys.argv[1:]:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'),str(Path(__file__).resolve().parent)]

from vibeweights.anchor11fo import AnchorInquiry, ARMS, PREFIX
from vibeweights.world11eh import School
if __package__:
    from . import ask11ek as ek
else:
    import ask11ek as ek

PANELS = ('ek','next','probe','fresh','markt','atelier','hafen')


def require(ok, label):
    if not ok:
        raise ArithmeticError(label)


def train(pool, answer, arm, budget):
    actor = AnchorInquiry(**pool,arm=arm)
    decisions = []
    remaining = ek.LIMITS[budget]
    while remaining>0:
        q = actor.next_question(remaining=remaining if budget=='bits' else None)
        if not q:
            break
        require(len(actor.log)<PREFIX or q.kind=='word','unexpected tariff')
        review = actor.suspicions() if arm!='local' and len(actor.log)>=PREFIX else {}
        actor.answer(q,answer(q))
        r = actor.log[-1]
        decisions.append([*astuple(r),review.get(q.item)])
        remaining -= r.sent+r.received if budget=='bits' else 1
    require(remaining>=0 and len(decisions)>=PREFIX,'budget')
    school = School('inquiry',actor.router,ek.TERMS,ek.CUES,('local',))
    for j,world in enumerate(actor.router.labels):
        for i,cue in enumerate(ek.CUES):
            school = school.record('inquiry',world,'local',cue,1,ek.TERMS[(i+j)%3])
    raw = ek.Council.from_school(school).pack()
    return raw,dict(model=ek.sha256(raw).hexdigest(),size=len(raw),log=decisions,
                    bits=sum(r.sent+r.received for r in actor.log),calls=len(actor.log))


def teach(pool,teacher):
    if __package__:
        from . import paths11fj as fj
    else:
        import paths11fj as fj
    def answer(q):
        return fj.fd.reply(teacher,q)
    budgets = {}
    models = {}
    reverse = {k:list(reversed(v)) for k,v in pool.items()}
    for budget in ek.LIMITS:
        arms = {}
        for arm in ARMS:
            raw,row = train(pool,answer,arm,budget)
            require((raw,row)==train(reverse,answer,arm,budget),'order sensitivity')
            if arm=='local':
                paid = [d[1] for d in row['log'][:PREFIX]]
                public = dict(pool=pool,paid=paid)
                baseline,_ = fj.continuation(public,'none',{},budget,answer)
                require(raw==baseline,'FJ baseline')
            else:
                local = arms['local']
                require(row['log'][:PREFIX]==local['log'][:PREFIX],'different prefix')
                require((row['calls'],row['bits'])==(local['calls'],local['bits']),'unequal cost')
            models[row['model']] = raw.decode()
            arms[arm] = row
        budgets[budget] = arms
    return dict(models=models,budgets=budgets)


def assess(exam,models):
    outputs = {}
    for digest,raw in models.items():
        council = ek.Council.unpack(raw.encode(),digest)
        stats = ek.assessment(council,exam)
        groups = [exam['old'],exam['reserve']]
        predictions = [[council.ask('inquiry',row[0],ek.CUES[0],*ek.TERMS[:2]).expert
                        for row in group] for group in groups]
        require(ek.sha256(ek.packed(predictions[1])).hexdigest()==stats['pin'],'prediction digest')
        require(council.pack()==raw.encode(),'changed model')
        outputs[digest] = dict(predictions=predictions,score=stats)
    return outputs


def worker(task, payload):
    cmd = [sys.executable,'-I','-B','-W','error',str(Path(__file__).resolve()),task]
    with TemporaryDirectory() as folder:
        raw = subprocess.check_output(cmd,input=ek.packed(payload),cwd=folder,timeout=120)
    return json.loads(raw)


def solved(exam, predictions):
    return {i for i,((_,label,_),value) in enumerate(zip(exam['reserve'],predictions[1],strict=True))
            if label and value==label}


def run():
    if __package__:
        from . import lesson11ek
    else:
        import lesson11ek
    panels = {}
    tuition = {}
    for name in PANELS:
        pool,teacher,exam = lesson11ek.split(Path(__file__).parent,name)
        tuition[name] = [pool,teacher]
        panels[name] = dict(pool=pool,exam=exam,teacher=ek.sha256(ek.packed(teacher)).hexdigest())
    trained = worker('teach',tuition)
    del tuition, teacher
    outputs = worker('assess',{p:[panels[p]['exam'],trained[p]['models']] for p in PANELS})
    totals = {budget:{arm:dict.fromkeys(('right','wrong','false','missing','old_missed',
                                        'calls','bits','reviews','gained','lost'),0)
                      for arm in ARMS} for budget in ek.LIMITS}
    for name,panel in panels.items():
        panel.update(budgets=trained[name]['budgets'],outputs=outputs[name])
        for budget,arms in panel['budgets'].items():
            reference = solved(panel['exam'],outputs[name][arms['local']['model']]['predictions'])
            for arm,row in arms.items():
                out = outputs[name][row['model']]
                successes = solved(panel['exam'],out['predictions'])
                row.update(gained=sorted(successes-reference),lost=sorted(reference-successes))
                amounts = dict(out['score'],calls=row['calls'],bits=row['bits'],
                               reviews=sum(x[-1] is not None for x in row['log']),
                               gained=len(row['gained']),lost=len(row['lost']))
                for k in totals[budget][arm]:
                    totals[budget][arm][k] += amounts[k]
    passed = {}
    for budget,arms in totals.items():
        t,b = arms['target'],arms['local']
        passed[budget] = (t['wrong']+t['false']<b['wrong']+b['false']
                          and not t['old_missed'] and t['right']>=b['right'])
    return dict(schema='vw-fo-1',panels=panels,totals=totals,passed=passed,published=0,native_read=False)


if __name__=='__main__':
    if len(sys.argv)==1:
        data = run()
    else:
        routine = {'teach':teach,'assess':assess}[sys.argv[1]]
        data = {n:routine(*row) for n,row in json.load(sys.stdin).items()}
    sys.stdout.buffer.write(ek.packed(data)+b'\n')
