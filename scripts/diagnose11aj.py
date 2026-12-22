"""Post-hoc ceiling diagnostic. Perfect teacher categories only, no course updates."""
import sys
import json
import numpy as np
from episodes11ah import capture
from course11aj import tail, SEEDS
from vibeweights.course11aj import pairs, BUDGETS, LocalHead


def closure(i, j, y, a, b):
    # The control knows the task is agreement between two unknown partitions.
    edges = np.full((16,16),-1,dtype=int)
    np.fill_diagonal(edges,1)
    for left,right,same in zip(i,j,y):
        edges[left,5+right] = edges[5+right,left] = same
    for node in range(len(edges)):
        for left in np.flatnonzero(edges[:,node]>=0):
            for right in np.flatnonzero(edges[node]>=0):
                value = int(edges[left,node]==edges[node,right])
                if edges[left,right] not in (-1,value):
                    raise ValueError('inconsistent partition')
                edges[left,right] = value
    return edges[a,5+b]


def run(cal,test,seed):
    def make(labels,n,salt):
        x,z = labels
        i,j,y = pairs(x,z,True,n,[seed,2,salt])
        a,b = x[i],z[j]
        u,v = np.eye(11)[a],np.eye(11)[b]
        return a,b,y,{'original':np.hstack((abs(u-v),u*v,u+v)), 'ordered':np.eye(55)[a*11+b]}
    i,j,y,features = make(cal,128,0)
    a,b,gold,exam = make(test,256,1)
    results = []
    for n in BUDGETS:
        row = dict(n=n)
        for k,x in features.items():
            probe = LocalHead().fit(x[:n],np.eye(2)[y[:n]])
            row[k] = int((probe.scores(exam[k]).argmax(1)==gold).sum())
        answer = closure(i[:n],j[:n],y[:n],a,b)
        seen = np.isin(a*11+b,(i*11+j)[:n])
        row.update(known=int(seen.sum()), derived=int(((answer==gold)&~seen).sum()),
                   correct=int((answer==gold).sum()),abstain=int((answer<0).sum()))
        results.append(row)
    return dict(seed=seed, results=results)


if __name__ == '__main__':
    rows,_,labels = capture(sys.argv[1])
    cal = np.repeat(np.arange(5),24),np.array([r[0] for r in rows['cal']])
    test = np.repeat(np.arange(5),16),np.array([r[0] for r in tail(sys.argv[1],labels)])
    for seed in SEEDS:
        print('PT11AJ ORACLE '+json.dumps(run(cal,test,seed),separators=(',',':')))
