"""Paired comparison of one-time weight transfer and local teaching."""
from io import BytesIO
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from vibeweights import prior11lg as lg
from vibeweights.portable11jo import predict

if __package__:
    from . import cumulative11le as le
else:
    import cumulative11le as le

kl = le.kl
ARMS = ('selected','early','latest','partial','shifted')


def detached(state, later):
    payload = BytesIO()
    np.savez(payload, state=np.frombuffer(state.dump(),dtype='u1'), lessons=later)
    with TemporaryDirectory() as work:
        result = subprocess.run([sys.executable,'-I','-B','-W','error',lg.__file__],
                                input=payload.getvalue(),cwd=work,capture_output=True,
                                check=True,timeout=120)
    out = np.load(BytesIO(result.stdout),allow_pickle=False)
    if out.shape!=(11,state.signed.shape[1],len(later),later.shape[-1]) or out.dtype!=np.int64:
        raise ValueError('incomplete LG replay')
    return out


def dual(block, prior):
    """Refit in sample space, correcting the targets for the fixed moment."""
    c,n,d = block.shape
    x = block.reshape(-1,d).astype(float)
    y = np.eye(c).repeat(n,axis=0)
    penalty = np.sum(x*x)/len(x)
    w0 = prior.reshape(d,-1)/penalty
    target = np.tile(y,prior.shape[1])-x@w0
    w = w0+x.T@np.linalg.solve(x@x.T+penalty*np.eye(len(x)),target)
    q = np.rint(w.T*10**9).astype('i8')
    return kl.jy.ju.unit(q).reshape(-1,c,d)


def evaluate(ledger, seed, local, banks, exam=None):
    if local.shape!=(8,26,2048) or tuple(banks)!=kl.MODES:
        raise ValueError('invalid classes or horizon')
    initial = local[:,:6]
    shifts = [np.zeros((2048,8))]
    names = ['hard']
    for mode,bank in banks.items():
        choices = lg.links(initial,bank)
        for arm in ARMS:
            shifts.append(lg.impulse(initial,bank,choices[arm]))
            names.append((mode,arm))
            ledger.sharing[mode][arm] += int((choices[arm]>=0).sum())
    prior = np.stack(shifts,axis=1)
    state = lg.Student.start(initial, prior)
    history = detached(state,local[:,6:])
    # Independent reference holds whole lessons and the initial teacher.
    teachers = le.teachers(local[:,:2],banks)[2::2]
    ledger.cost.update(restarts=1, initial_bytes=len(state.dump()), moment_heads=len(shifts),
                       updates=10*len(shifts))
    for j,heads in enumerate(history):
        n = 6+2*j
        if not np.array_equal(heads,dual(local[:,:n],prior)):
            raise ArithmeticError(f'dual mismatch at {j}')
        if not np.array_equal(heads[0],kl.teach(local[:,:n])):
            raise ArithmeticError('different local reference')
        ledger.cost.update(checked=len(heads), clean=1)
        soft = le.reference(local[:,:n],teachers)
        tasks = []
        if j<10:
            tasks.append(('later',local[:,n:n+2]))
        if exam is not None and j in (0,10):
            tasks.append(('fixed2' if j==0 else 'fixed12',exam))
        for phase,batch in tasks:
            x = batch.reshape(-1,2048)
            truth = np.arange(8).repeat(batch.shape[1])
            forecasts = {k:predict(x,h)[0] for k,h in zip(names,heads,strict=True)}
            for i,mode in enumerate(kl.MODES):
                answers = {k:forecasts[mode,k] for k in ARMS}
                answers.update(hard=forecasts['hard'], soft=predict(x,soft[i])[0])
                ledger.compare(phase,mode,seed,answers,truth,'selected','hard')
                if phase=='later' and j in (0,9):
                    ledger.compare('later'+str(j+2),mode,seed,answers,truth,'selected','hard')


def run(folder, originals):
    train,held = kl.pools(folder)
    kk, ks = le.study.Ledger(), le.study.Ledger()
    for j,examples in enumerate(train):
        for side,local,_,banks in kl.prepare(examples,28100+j):
            evaluate(kk,28100+j,local,banks,held[j,side::2])
    for seed,local,banks in le.ks_jobs(originals):
        evaluate(ks,seed,local,banks)
    return dict(schema='vw-moment-1',kk=kk.finish(),ks=ks.finish(),published=0)


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: prior11lg.py KK_DIRECTORY ORIGINALS')
    print(kl.jo.wire(run(*sys.argv[1:])).decode())
