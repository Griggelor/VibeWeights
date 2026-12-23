"""Exploratory ridge probes, scored by lecture on pre-labelled stills."""
from hashlib import sha256
import argparse
from material11ax import HERE,Path,json,np,require


def features(x):
    x=x.astype(float)
    def grid(a):
        return a.reshape(len(x),12,16,16,16).mean((2,4)).reshape(len(x),-1)
    def lines(a):
        contrast=a-.5*(np.roll(a,3,axis=1)+np.roll(a,-3,axis=1))
        contrast=contrast[:,3:-3,:].clip(0,100)
        fields=[]
        for w in (16,32,64):
            v=contrast.reshape(len(x),contrast.shape[1],-1,w).mean(-1)
            fields.append(np.sort(v.reshape(len(x),-1),axis=1)[:,-12:])
        return np.hstack(fields)
    return np.hstack([grid(x),grid(abs(x-np.roll(x,1,1))),grid(abs(x-np.roll(x,1,2))),
                      lines(x),lines(x.transpose(0,2,1))])


def measure(data):
    a=json.loads((HERE/'annotations.json').read_text())
    labels=np.array(a['labels'])
    ids,t=data['origin'].T
    require(a['frames']==str(data['digest']) and len(labels)==len(ids),'wrong image set')
    train=(labels>=0)&(ids%4!=0)
    test=(labels>=0)&(ids%4==0)
    permutation=np.arange(len(ids))
    for n in np.unique(ids):
        ix=np.flatnonzero(ids==n)
        ix=ix[t[ix].argsort()]
        permutation[ix]=np.roll(ix,len(ix)//2)
    def standard(x):
        z=x-x[train].mean(0)
        z=z/np.maximum(x[train].std(0),.1)
        return z/np.sqrt((z[train]**2).sum(1).mean())
    v=standard(data['visual'])
    x=standard(data['text'].astype(float))
    def fit(z):
        k=z@z[train].T
        y=labels[train]*2.-1
        # Class weights use training counts alone.
        reg=np.diag([2*np.mean(y==a) for a in y])
        return k@np.linalg.solve(k[train]+reg,y)
    def joint(b):
        return np.hstack((x,b))/np.sqrt(2)
    pred=dict(majority=np.full(len(x),np.sign(labels[train].mean()-.5)),text=fit(x),
              image=fit(v),both=fit(joint(v)))
    moved=v.copy()
    moved[test]=v[permutation[test]]
    pred.update(shifted=fit(joint(moved)),image_shifted=fit(moved))
    def summary(mask):
        result={}
        for name,val in pred.items():
            tn,fp,fn,tp=map(int,np.bincount(2*labels[mask]+(val[mask]>0),minlength=4))
            ba=round((tn/(tn+fp)+tp/(tp+fn))/2,6) if (tp+fn)*(tn+fp)>0 else None
            result[name]=[tn,fp,fn,tp,ba]
        return result
    return dict(frames=a['frames'],n=len(ids),train=int(train.sum()),positive=int(labels[train].sum()),
                test=int(test.sum()),all=summary(test),
                by_lecture={int(n):summary(test&(ids==n)) for n in np.unique(ids[test])},
                order=list(pred),items=[[int(n),int(s),int(y),*[int(u[j]>0) for u in pred.values()]]
                  for j,(n,s,y) in enumerate(zip(ids,t,labels)) if test[j]])


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('folder',type=Path)
    a.add_argument('--extract',action='store_true')
    opt=a.parse_args()
    file=opt.folder/'features.npz'
    if opt.extract:
        with np.load(opt.folder/'boards.npz',allow_pickle=False) as data:
            pics=data['frames']
            np.savez_compressed(file,origin=data['origin'],text=data['text'],visual=features(pics),
                                digest=sha256(pics.tobytes()).hexdigest())
    with np.load(file,allow_pickle=False) as data:
        r=measure(data)
    print(r['train'],r['positive'],r['test'],r['all'])
    (opt.folder/'board.json').write_text(json.dumps(r,indent=1)+'\n')
