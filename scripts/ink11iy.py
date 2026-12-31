"""Frozen IS coefficients on handwriting. Only numerical aggregates leave the lab."""
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import gzip
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import numpy as np

from vibeweights import fused11gm as gm, ink11iy as lab
from vibeweights.source11is import Model
from vibeweights.specialists11gh import pin,wire

ARCHIVE=Path(__file__).resolve().parents[1]/'docs/evidence/pt11'
UCI='6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8'
MNIST='3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92'
SEEDS=range(27520,27528)
WORKER="""
import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from portable import Head
x=np.load('items.npy',allow_pickle=False)
result=[]
for data,digest in json.load(sys.stdin):
    model=Head.restore(data.encode(),digest)
    weights=dict(model.weights)
    m=np.asarray([weights[str(i)] for i in range(45)],dtype=np.int64)
    if max(sum(abs(int(k)) for k in row) for row in m)*int(np.abs(x).max()) >= 2**63:
        raise ArithmeticError('integer accumulation')
    decisions=(x@m.T<0).astype(np.uint8)
    for i in (0,len(x)//2,len(x)-1):
        inputs=tuple(map(int,x[i]))
        if tuple(decisions[i])!=model.solve(tuple((str(j),inputs) for j in range(45))):
            raise ArithmeticError('portable prediction mismatch')
    result.append(decisions)
if any(k.startswith('vibeweights') for k in sys.modules):
    raise ArithmeticError('project loaded')
sys.stdout.buffer.write(np.asarray(result).tobytes())
"""


def load(path,*,second=False):
    if path is None:
        spec=importlib.util.find_spec('sklearn')
        if not spec:
            raise RuntimeError('install scikit-learn to access the bundled UCI data')
        raw=gzip.decompress((Path(spec.origin).parent/'datasets/data/digits.csv.gz').read_bytes())
        if pin(raw)!=UCI:
            raise ValueError('different digit data')
        table=np.loadtxt(io.BytesIO(raw),delimiter=',',dtype=np.int64)
        return table[:1100,:-1],table[:1100,-1],table[1100:,:-1],table[1100:,-1]
    raw=Path(path).read_bytes()
    if pin(raw)!=MNIST:
        raise ValueError('wrong AV release')
    with np.load(io.BytesIO(raw),allow_pickle=False) as data:
        train,labels,x,y=(data[k].astype(np.int64) for k in ('trainx','trainy','t10kx','t10ky'))
    lo,hi=(100,300) if second else (0,100)
    ids=sorted(i for k in range(10) for i in np.flatnonzero(y==k)[lo:hi])
    if len(ids)!=10*(hi-lo):
        raise ValueError('incomplete test classes')
    return train.reshape(len(train),-1),labels,x[ids].reshape(len(ids),-1),y[ids]


def calibrated():
    base=(ARCHIVE/'source11is/is.json').read_bytes()
    d=json.loads(base)
    ref=(ARCHIVE/'effort11hy/io.json').read_bytes()
    if pin(ref)!=d['base'] or pin(base)!='e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa':
        raise ValueError('unbound historical weights')
    return pin(base),(tuple(json.loads(ref)['beta_gp2']),Model(tuple(d['gates']),tuple(d['motion'])),tuple(d['control']))


def deploy(weights,origins,images):
    heads=[lab.export(rows,origins) for rows in weights]
    x=np.column_stack([images,np.ones(len(images),dtype=np.int64)])
    with TemporaryDirectory() as root:
        path=Path(root)
        shutil.copyfile(gm.__file__,path/'portable.py')
        (path/'apply.py').write_text(WORKER,encoding='utf-8')
        np.save(path/'items.npy',x,allow_pickle=False)
        cases=[(raw.decode(),pin(raw)) for raw in (head.pack() for head in heads)]
        out=subprocess.check_output([sys.executable,'-I','-B','-W','error','apply.py'],
                                    cwd=root,input=wire(cases),timeout=120)
    answers=np.frombuffer(out,dtype=np.uint8).reshape(len(heads),len(x),45)
    # Independent centering on raw pixels instead of the exported intercept.
    for j,c in enumerate(origins):
        z=6*images-np.asarray(c,dtype=np.int64)
        rows=[head[j] for head in weights]
        if max(sum(map(abs,row)) for row in rows)*int(np.abs(z).max())>=2**63:
            raise ArithmeticError('unsafe accumulation')
        if not np.array_equal(answers[:,:,j].T,z@np.asarray(rows,dtype=np.int64).T<0):
            raise ArithmeticError('different portable vote')
    return answers


def results(labels,answers,broken):
    predicted,ties=lab.vote(answers)
    confusion=np.bincount(labels*10+predicted,minlength=100).reshape(10,10)
    hits=kept=0
    for j,(a,b) in enumerate(lab.PAIRS):
        good=int(np.sum(((labels==a)&(answers[:,j]==0))|((labels==b)&(answers[:,j]==1))))
        hits+=good
        if j not in broken:
            kept+=good
    return (int(confusion.trace()),ties,hits,kept,confusion.tolist(),sha256(answers.tobytes()).hexdigest())


def experiment(path=None,seeds=SEEDS):
    x,y,exam,truth=load(path)
    base,calibration=calibrated()
    data=[]
    for seed in seeds:
        ids=lab.split(y.tolist(),seed)
        images={i:tuple(map(int,x[i])) for block in ids for i in block}
        if len(set(images.values()))!=730:
            raise ArithmeticError('repeated training image')
        prepared=[lab.prepare(images,ids,j,seed) for j in range(45)]
        order=Random(f'iy-bad-{seed}').sample(range(45),45)
        for n in (0,15,45):
            broken=order[:n]
            rows,credits,origins=[],[],[]
            for j,(origin,initial,events,offers) in enumerate(prepared):
                side=Random(f'iy-side-{seed}-{j}').randrange(2)
                active=tuple(o.inverted() if i==side and j in broken else o for i,o in enumerate(offers))
                weights,c=lab.train(j,initial,events,active,*calibration)
                rows.append(weights)
                credits.append(c)
                origins.append(origin)
            if not n:
                clean=rows
            for j in range(45):
                if rows[j][-1]!=clean[j][-1] or (j not in broken and rows[j]!=clean[j]):
                    raise ArithmeticError('unrelated state changed')
            heads=tuple(zip(*rows,strict=True))
            if len(heads)!=len(lab.ARMS):
                raise ArithmeticError('incomplete arms')
            votes=deploy(heads,origins,exam)
            data.append((seed,n,pin(wire(ids)),pin(wire(credits)),pin(wire(heads)),
                         [results(truth,a,broken) for a in votes]))
    return dict(schema='vw-ink-1',published=0,base=base,dataset='uci' if path is None else 'mnist',
                size=len(truth),arms=lab.ARMS,rows=data)


if __name__=='__main__':
    if len(sys.argv)>2:
        raise SystemExit('supply the AV npz file or no argument for UCI')
    print(wire(experiment(*sys.argv[1:])).decode())
