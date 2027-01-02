"""Small post-transfer audit. No access to a host, task name or held-out input."""
import numpy as np
from vibeweights import choice12 as c, growth12 as g, head12 as h


def _mutations(vectors,parent):
    # Local neighbourhood only, with the original hidden-feature encoding.
    edits = np.vstack([np.eye(22,dtype=int)*v for v in (1,-1,2,-2)])
    return np.vstack([vectors,parent+edits])


def review(student,ask,*,budget=4,expand=True):
    if (type(budget) is not int or budget<0 or student.head is None or student.pending):
        raise ValueError('settled head and nonnegative budget required')
    source = student.head
    keys = student.keys
    parent = np.array(student._weights[student._index])
    weights = np.array(student._weights)
    if expand:
        weights = _mutations(weights,parent)
    points = np.array([h._features(x,'hidden')+[1] for x in keys])
    predictions = (weights@points.T>0).astype(int)
    # De-duplicate functions on the legal training domain, preferring the old
    # index for ties. Never consult test inputs to merge candidate functions.
    _,live = np.unique(predictions,axis=0,return_index=True)
    live.sort()
    labels = student.labels
    for x,y in labels.items():
        live = live[predictions[live,keys.index(x)]==y]
    free = [j for j in range(len(keys)) if j not in student._used]
    checks = []
    state = 'keep'
    child = source
    for _ in range(budget):
        if not len(live) or not free:
            break
        counts = predictions[np.ix_(live,free)].sum(axis=0)
        confidence = abs(2*counts-len(live))
        if min(confidence)==len(live):
            break
        j = free.pop(int(np.argmin(confidence)))
        x = keys[j]
        y = ask(x)
        checks.append(x)
        if y is None:
            return dict(head=source,status='missing',checks=checks)
        if type(y) is not int or y not in (0,1):
            raise ValueError('bad independent judgement')
        live = live[predictions[live,j]==y]
        labels[x] = y
    if any(g.infer(source,x)!=y for x,y in labels.items()):
        # Prefer the smallest functional change on the known domain, then
        # the sparser head. A separate export leaves the old lesson intact.
        distance = np.sum(predictions[live]!=predictions[student._index],axis=1)
        size = np.count_nonzero(weights[live],axis=1)
        index = int(live[np.lexsort((live,size,distance))[0]])
        child = c._head(weights[index].tolist())
        state = 'mutate' if index>=len(student._weights) else 'replace'
    if any(g.infer(child,x)!=y for x,y in labels.items()):
        raise ValueError('unconfirmed revision')
    return dict(head=child,status=state,checks=checks)
