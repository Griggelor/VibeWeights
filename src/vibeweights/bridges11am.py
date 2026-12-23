"""Balanced exams with a costed prior and selectable acquisition criteria."""
import numpy as np
from .course11ai import require
from .bridges11al import examples, values, leverage, count_components, SOURCE, BUDGETS
from .roles11ak import fit as base_fit, predict as base_predict, ridge

TASKS = ('before','after','opposite','conditional')


def cases(seed, domain, labels, exam):
    ids, truth, code = examples(seed,domain,labels,exam)
    # Reverse the order condition when the group changes.
    return ids, np.vstack((truth,np.where(truth[2]>0,truth[1],truth[0]))), code


def balanced(truth, seed):
    rng = np.random.default_rng(seed)
    selected = []
    for sign in (-1,1):
        pool = np.flatnonzero(truth == sign)
        require(len(pool)>0,'missing answer class')
        selected.extend(np.concatenate([rng.permutation(pool) for _ in range(1+128//len(pool))])[:128])
    return rng.permutation(selected)


def design(x,y):
    return np.column_stack((x,y,(x[:,:,None]*y[:,None,:]).reshape(len(x),-1)))


def fit(kind,x,y,z,prior=None):
    if kind!='interaction':
        return base_fit(kind,x,y,z,prior)
    a = design(x,y)
    width = x.shape[1]
    center = None if prior is None else np.r_[prior,np.zeros(a.shape[1]-width)]
    w = ridge(a,z,center)
    return w,-w[width:2*width]


def predict(kind,model,x,y):
    if kind=='interaction':
        return design(x,y)@model
    return base_predict(kind,model,x,y)


def acquire(x,y,ask,kind,arm,seed,prior=None):
    order = np.random.default_rng(seed).permutation(len(x))
    taken,labels,models = [],[],[]
    for j in range(max(BUDGETS)):
        if j<4:
            i = order[j]
        else:
            if arm not in ('bridge','uncertain','mix'):
                raise ValueError('unknown policy')
            score = np.ones(len(x))
            if arm!='uncertain':
                score *= leverage(x,y,taken)
            if arm!='bridge':
                w,_ = fit(kind,x[taken],y[taken],np.array(labels),prior)
                score /= .15+abs(predict(kind,w,x,y))
            score[taken] = -np.inf
            i = order[score[order].argmax()]
        taken.append(int(i))
        labels.append(ask(int(i)))
        if j+1 in BUDGETS:
            models.append(fit(kind,x[taken],y[taken],np.array(labels),prior)[0])
    require(len(set(taken))==128,'duplicate purchase')
    return models,taken


def trial(seed,ly,ty,lesson,exams,detailed):
    source,target,exam = cases(seed,0,ly,False),cases(seed,1,ly,False),cases(seed,1,ty,True)
    require(not set(target[2]) & set(exam[2]), 'target overlap')
    sx,sy = values(lesson,source[0],0)
    x,y = values(lesson,target[0],1)
    output = {}
    for k,name in enumerate(TASKS):
        kind = ('ordered','ordered','factor','interaction')[k]
        prior = fit(kind,sx[:SOURCE],sy[:SOURCE],source[1][k,:SOURCE])[1]
        ids = balanced(exam[1][k],[seed,k,9212])
        tests = [(p[ids],q[ids]) for p,q in (values(e,exam[0],1) for e in exams)]
        truth = exam[1][k,ids]
        scores = {}
        for arm in (('bridge','uncertain','mix','transfer') if detailed else ('mix','transfer')):
            models,taken = acquire(x,y,target[1][k].__getitem__,kind,'mix' if arm=='transfer' else arm,
                                   [seed,k,921],prior if arm=='transfer' else None)
            scores[arm] = dict(curve=[[int(np.count_nonzero((predict(kind,m,p,q)>=0)==(truth>0)))
                                      for p,q in tests] for m in models],
                               distinct=len(set(target[2][taken[:16]])),
                               components=count_components(target[2][taken[:16]]))
        output[name] = dict(positive=int((truth>0).sum()),unique=len(set(ids)),arms=scores)
    return output
