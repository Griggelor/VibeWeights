"""Cross-task learning and exact elimination of the intermediate pair bank."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys
import numpy as np
from vibeweights import stack11jh as stack
from vibeweights.specialists11gh import normalized,wire,pin,UNIT
from vibeweights.orient11ja import Snapshot
if __package__:
    from . import judge11jc as jc
else:
    import judge11jc as jc

lab=jc.lab
ARMS=('stack','vote','review','sum','local29','local20','self','mean','one')
WORKER="""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from portable import Head
x=np.load('exam.npy',allow_pickle=False)
out=[]
for k,stamp in enumerate(sys.argv[1:]):
    head=Head.restore(Path(str(k)).read_bytes(),stamp)
    table=dict(head.weights)
    m=np.asarray([table[str(i)] for i in range(10)],dtype=np.int64)
    if len(table)!=10 or int(abs(x).max())*max(sum(map(abs,r)) for r in m.tolist())>=2**63:
        raise ValueError('bad compact head')
    scores=x@m.T
    z=tuple(x[0].tolist())
    if scores[0].tolist()!=[head.score(str(i),z) for i in range(10)]:
        raise ValueError('changed score')
    out.append(scores)
if any(k.startswith('vibeweights') for k in sys.modules):
    raise ValueError('learner loaded')
sys.stdout.buffer.write(np.asarray(out).tobytes())
"""


def isolated(models,exam):
    with TemporaryDirectory() as root:
        base=Path(root)
        shutil.copyfile(jc.ink.gm.__file__,base/'portable.py')
        (base/'predict.py').write_text(WORKER,encoding='utf-8')
        np.save(base/'exam.npy',exam,allow_pickle=False)
        stamps=[]
        for i,model in enumerate(models):
            data=model.pack()
            (base/str(i)).write_bytes(data)
            stamps.append(pin(data))
        raw=subprocess.check_output([sys.executable,'-I','-B','-W','error','predict.py',*stamps],
                                    cwd=base,timeout=120)
        return np.frombuffer(raw,dtype=np.int64).reshape(len(models),len(exam),10)


def tally(values):
    scores=np.zeros((len(values),10),dtype=np.int64)
    for i,(a,b) in enumerate(lab.PAIRS):
        scores[:,a]+=values[:,i]>=0
        scores[:,b]+=values[:,i]<0
    return scores


def direction(view,beta):
    if not view.offers:
        return view.own
    return view.combine(view.weights(beta),False)


def prepare(seed,data):
    x,y,exam,gold=data
    offset=1000 if len(y)==60000 else 0
    slots=tuple(tuple(Random(f'jh-{seed}-{k}').sample(np.flatnonzero(y==k).tolist()[offset:],93))
                for k in range(10))
    pixels={i:tuple(x[i].tolist()) for block in slots for i in block}
    if len(set(pixels.values()))!=930:
        raise ValueError('reused training image')
    prepared=tuple(lab.prepare(pixels,slots,j,seed) for j in range(45))
    return slots,pixels,prepared


def answers(model,exam):
    return stack.product(exam,stack.bank(model).T)


def fold(bank,paid,lessons,test):
    z=answers(bank,paid)
    # The receiver makes all ten-way predictions before the target block is read.
    decisions=tally(z).argmax(axis=1)
    targets=lessons(decisions)
    layer=stack.fit(z,targets,10,UNIT)
    result=layer.fold(bank)
    if not np.array_equal(layer.apply(answers(bank,test)),answers(result,test)):
        raise ArithmeticError('different composed scores')
    return result


def school(seed,data,beta):
    x,y,exam,gold=data
    slots,pixels,prepared=prepare(seed,data)
    def selected(start):
        return [i for block in slots for i in block[start:93]]
    test=stack.augment(exam)
    positions=selected(73)
    paid=stack.augment(x[positions])
    def lessons(decisions):
        if decisions.shape!=(200,) or not np.isin(decisions,np.arange(10)).all():
            raise ValueError('incomplete forecasts')
        return y[positions]
    origins=[a[0] for a in prepared]
    fits=[lab.ridge(initial+visits) for _,initial,visits,_ in prepared]
    signs=np.array([[int(k==a)-int(k==b) for a,b in lab.PAIRS] for k in range(10)],np.int64)
    for mode in range(4):
        rows=[]
        for j,(_,initial,visits,_) in enumerate(prepared):
            offers,_=jc.previous.perturb(seed,j,mode,prepared)
            view=jc.previous.capture(fits[j],initial+visits,offers)
            raw=direction(view,beta)
            if raw!=direction(jc.previous.capture(fits[j],initial+visits,offers[::-1]),beta):
                raise ArithmeticError('unstable source order')
            one=view.without('0')
            last=direction(one.without('1'),beta)
            if last!=fits[j]:
                raise ArithmeticError('stale contribution')
            rows.append((raw,view.combine((1000,1000),False),direction(one,beta),last))
        vote,mean,single,own=zip(*rows,strict=True)
        def as_bank(values):
            return lab.export(tuple(map(normalized,values)),origins)
        full=as_bank(vote)
        main=fold(full,paid,lessons,test)
        def own_model(start):
            ids=selected(start)
            layer=stack.fit(x[ids],y[ids],10,1)
            model=layer.fold()
            if not np.array_equal(answers(model,test),layer.apply(exam)):
                raise ArithmeticError('local fold mismatch')
            return model
        revised=[]
        for j, (origin,initial,visits,_) in enumerate(prepared):
            offers,_=jc.previous.perturb(seed,j,mode,prepared)
            extra=tuple((lab.center(pixels[i],origin),t) for k,t in zip(lab.PAIRS[j],(1,-1),strict=True)
                        for i in slots[k][73:93])
            history=initial+visits+extra
            revised.append(direction(jc.previous.capture(lab.ridge(history),history,offers),beta))
        local=fold(as_bank(own),paid,lessons,test)
        if mode==0:
            baseline=fold(as_bank(fits),paid,lessons,test)
        if local!=baseline:
            raise ArithmeticError('incomplete removal')
        models=(main,lab.export(vote,origins),lab.export(revised,origins),
                stack.head(stack.product(signs,stack.bank(full))),own_model(64),own_model(73),local,
                fold(as_bank(mean),paid,lessons,test),fold(as_bank(single),paid,lessons,test))
        compact=iter(isolated([m for m in models if len(m.weights)==10],test))
        outcomes=[]
        for model in models:
            scores=answers(model,test)
            if len(model.weights)==45:
                scores=tally(scores)
            elif not np.array_equal(scores,next(compact)):
                raise ArithmeticError('changed after restart')
            ties=int(np.count_nonzero((scores==scores.max(axis=1)[:,None]).sum(axis=1)>1))
            table=np.bincount(gold*10+scores.argmax(axis=1),minlength=100).reshape(10,10)
            outcomes.append((int(table.trace()),ties,table.tolist(),pin(wire(scores.tolist())),len(model.pack())))
        yield seed,mode,pin(wire(slots)),outcomes


def run(path=None):
    data=jc.images(path,800,875)
    beta=jc.frozen()
    first=27600 if path is None else 27608
    return dict(schema='vw-stack-1',published=0,fit=jc.FIT,dataset='uci' if path is None else 'mnist',
                size=len(data[-1]),arms=ARMS,rows=[r for s in range(first,first+8) for r in school(s,data,beta)])


if __name__=='__main__':
    if len(sys.argv)>2:
        raise SystemExit('usage: stack11jh.py [digits.npz]')
    print(wire(run(*sys.argv[1:])).decode())
