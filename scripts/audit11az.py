"""Measure shipped projections, row controls and offline reader parity."""
from assess11az import *
from vibeweights.language11az import Adapter
from vibeweights.qwen11az import digest


def audit(root):
    y,sources,gold,docs,old=dataset()
    a=Adapter(ROOT)
    assert a.sources==sources
    result=json.loads((D/'predictions.json').read_text(encoding='utf-8'))
    compact=np.array([sources.index(a.choose(t,'compact')) for t in docs[N:]])
    assert a.q is None
    with np.load(root/'signals.npz',allow_pickle=False) as data:
        full=scores(data['final'][N:],a.head).argmax(1)
    assert np.array_equal(full,result['final'])
    info=dict(compact=report(gold,compact),float_changes=int((compact!=result['lexicon']).sum()),
              compact_labels=compact.tolist(),file=digest(ROOT/'data/language/routes.npz'))
    for name,p in [('full',full),('compact',compact)]:
        info[name+'_fixed']=int(((old!=gold)&(p==gold)).sum())
        info[name+'_lost']=int(((old==gold)&(p!=gold)).sum())
    rng=np.random.default_rng(11663)
    rows=json.loads((root/'rows.json').read_text())
    with np.load(root/'weights.npz',allow_pickle=False) as data:
        w,ids=data['w'],data['ids']
    controls=[]
    for _ in range(32):
        x=average(rows,ids,rng.permutation(w))
        controls.append(report(gold,scores(x[N:],fit(x[:N],y)).argmax(1)))
    info['shuffled']=controls
    (D/'export.json').write_text(json.dumps(info)+'\n')
    print({k:v for k,v in info.items() if k not in ('compact_labels','shuffled')})
    print('shuffled',np.mean(controls,axis=0),np.min(controls,axis=0),np.max(controls,axis=0))


if __name__=='__main__':
    audit(Path(sys.argv[1]))
