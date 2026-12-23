"""Reproducible, disposable cache of the visual front end. No test pages in training."""
import json
from pathlib import Path
from hashlib import sha256
import argparse
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from paper11aw import sheet,TASKS,OFFERS,N
from vibeweights.sheet11aw import scan

COUNT=2048
EACH=256
SIZE=64
CODES=sorted({t for _,train,test,_ in TASKS for t in train+test})
CODE={q:i for i,q in enumerate(CODES)}
assert len(CODES)<256
TYPE=np.dtype([('ink','u1',(4,196)),('cue','u1'),('parsed','?'),('other','u1'),
               ('second','u1',(4,196)),('answer','<f8'),('truth','u1',(4,)),
               ('kind','u1'),('mark','?')])


class Images:
    def __init__(self,root):
        self.pictures=[]
        self.pool=[]
        from boards11av import combinations
        self.boards=combinations()
        self.hands=[]
        with np.load(Path(root)/'digits.npz',allow_pickle=False) as d:
            for name in ('train','t10k'):
                x=d[name+'x']
                y=d[name+'y']
                self.pictures.append(x.reshape(len(y),196).astype(np.float32)/255.)
                self.hands.append(y)
                self.pool.append([np.flatnonzero(y==k) for k in range(10)])
        self.lookup=[np.concatenate(g) for g in self.pool]


def digest_file(path):
    with open(path,'rb') as f:
        h=sha256()
        for b in iter(lambda:f.read(1048576),b''):
            h.update(b)
        return h.hexdigest()


def build(job):
    root,folder,name,count=job
    data=Images(root)
    test=name=='exam'
    if test:
        a=np.repeat(np.arange(N*3),EACH)
        np.random.default_rng(7441).shuffle(a)
        a=a.reshape(-1,SIZE)
        count=len(a)
    out=folder/(name+'.npy')
    cache=np.lib.format.open_memmap(out,mode='w+',dtype=TYPE,shape=(count,SIZE))
    for j in range(count):
        seed=163 if test else list(OFFERS).index(name)
        rng=np.random.default_rng([98123,seed,j])
        extra={} if not test else dict(ids=a[j]//3,variation=a[j]%3)
        (images,refs,txt),teacher=sheet(data,rng,name,test,**extra)
        ink,ok=scan(images,refs)
        r=cache[j]
        r['ink']=np.rint(ink*255).astype(np.uint8)
        r['parsed']=ok
        r['cue']=[CODE[v] for v in txt]
        r['other']=[CODE[v] for v in teacher['other']]
        for k,t in [('answer','y'),('truth','x'),('kind','ids'),('mark','byline'),('second','second')]:
            r[k]=teacher[t]
    cache.flush()
    print(name,len(cache),flush=True)
    return name,digest_file(out)


def prepare(root,folder,count=COUNT,workers=4):
    folder.mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(workers) as pool:
        hashes=dict(pool.map(build,[(root,folder,name,count) for name in [*OFFERS,'exam']]))
    hashes['handwriting']=digest_file(root/'digits.npz')
    (folder/'leaves.json').write_text(json.dumps(hashes,indent=2)+'\n')


class Leaves:
    def __init__(self,root,folder,expected=None):
        self.hashes=json.loads((folder/'leaves.json').read_text())
        if expected is not None and self.hashes!=expected:
            raise ValueError('wrong material')
        self.papers={}
        for name in [*OFFERS,'exam']:
            path=folder/(name+'.npy')
            if digest_file(path)!=self.hashes[name]:
                raise ValueError('page drift')
            self.papers[name]=np.load(path,mmap_mode='r')
        if digest_file(root/'digits.npz')!=self.hashes['handwriting']:
            raise ValueError('wrong handwriting')
        self.images=Images(root)


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('root',type=Path)
    a.add_argument('folder',type=Path)
    a.add_argument('--workers',type=int,default=4)
    args=a.parse_args()
    prepare(args.root,args.folder,workers=args.workers)
