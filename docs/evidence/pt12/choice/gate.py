"""Experimental admission. A host may guide questions before it can win a head."""
import numpy as np
from vibeweights import choice12 as c, growth12 as g


def _separate(student,ask,allow):
    """The incumbent was refuted, but that does not verify its proposed successor."""
    live = student._live()
    local = c._best(live,student._prior)
    offer = student._index
    if local==offer:
        raise ValueError('no distinct alternative')
    candidates = [j for j in range(len(student.keys)) if j not in student._used
                  and student._votes[local,j]!=student._votes[offer,j]]
    verdict = 'local'
    if allow and candidates:
        votes = student._votes[np.ix_(live,candidates)]
        j = candidates[int(np.argmin(abs(votes.sum(axis=0))))]
        answer = ask(student.keys[j])
        if answer is not None and (type(answer) is not int or answer not in (0,1)):
            raise ValueError('invalid review')
        student._used.add(j)
        if answer is not None:
            student._labels[j] = answer
            verdict = 'confirmed' if student._votes[offer,j]==2*answer-1 else 'refuted'
        else:
            verdict = 'missing'
    if verdict!='confirmed':
        student._index = local
        student._origin = 'self'
    return verdict


def learn(teach,extra,sources,read,ask,*,mode='verify',limit=8):
    """The caller supplies the same four anonymous sources as in the main trial."""
    names = tuple(sources)
    if (mode not in ('standard','advice','verify') or limit not in (8,12)
            or len(names)!=4 or len(set(names))!=4 or len(teach)!=24
            or any(type(k) is not str or k in ('self','') for k in names)):
        raise ValueError('invalid course')
    pupil = c.Student(teach,extra)
    count = 0
    def question(x):
        nonlocal count
        if count>=limit:
            raise ValueError('budget exhausted')
        count += 1
        return ask(x)
    pupil.visit('self',None,question,budget=4)
    if pupil.pending or pupil.head is None:
        raise ValueError('incomplete initial lesson')
    rows = {k:{x:read(k,x) for x in teach[:8]} for k in names}
    hints = {k:c._support(pupil._votes,list(r.values())) for k,r in rows.items()}
    money = 3
    trace = []
    cost = 32
    while rows and count<limit:
        live = pupil._live()
        k = max(rows,key=lambda name:(c.rank_score(hints[name][live]),g.digest(list(rows[name].values()))))
        values = rows.pop(k)
        extend = money and c.rank_score(hints[k][live])>0
        if extend:
            money -= 1
        def value(x):
            if x not in values:
                values[x] = read(k,x)
            return values[x]
        event = pupil.visit(k,value,question,policy='all' if extend else 'sample')
        cost += len(values)-8
        decision = event['outcome']
        if decision=='adopt' and mode!='standard':
            decision = _separate(pupil,question,mode=='verify' and count<limit)
        # No provisional head is exported or carried forward unreviewed.
        pupil = c.Student.load(pupil.dump(),teach,extra)
        trace.append((k,decision))
    return dict(head=pupil.head,bits=count,reads=cost,trace=trace,owner=pupil.origin)
