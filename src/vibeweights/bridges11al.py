"""Query policies see activations and bought replies only. Scoring is teacher-side."""
import numpy as np
from .roles11ak import fit, hits, predict
from .course11ai import require

BUDGETS = (8,16,32,64,128)
SOURCE = 16
TASKS = ('before','after','opposite')
# Artificial teaching relations for three new vocabularies, never passed to the reader.
RANK = np.array([[3,1,0,4,5,2], [1,5,2,4,0,3], [5,4,1,0,3,2]])
BITS = np.array([[1,0,1,0,0,1], [1,0,0,1,1,0], [1,1,0,1,0,0]])


def examples(seed, domain, labels, exam):
    rng = np.random.default_rng([seed,domain,int(exam),811])
    grid = np.array([(a,b) for a in range(6) for b in range(6)
                     if ((2*a+b+domain)%3 == 1) == exam])
    # The pool contains repeated combinations with different observed windows.
    n = 256 if exam else 192
    a,b = np.concatenate([rng.permutation(grid) for _ in range(1+n//len(grid))])[:n].T
    ids = [np.array([rng.choice(np.flatnonzero(labels[domain+i]==k)) for k in col])
           for i,col in enumerate((a,b))]
    left, right = RANK[domain,a], RANK[domain+1,b]
    truth = [left<right, left>right, BITS[domain,a] != BITS[domain+1,b]]
    return ids, np.asarray(truth, float)*2-1, a*6+b


def values(data, ids, d):
    return data[d][ids[0]], data[d+1][ids[1]]


def leverage(x, y, selected):
    """Effective resistance with a ridge. Vertices are distributions of output activity."""
    edge = np.column_stack((x, -y))
    gram = edge[selected].T @ edge[selected] + .05*np.eye(edge.shape[1])
    return np.einsum('ij,ji->i', edge, np.linalg.solve(gram, edge.T))


def acquire(x, y, ask, method, policy, seed, prior=None):
    """One reply per question, shared random starting pairs, fresh fit at each budget."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(x))
    taken, answers, models = [], [], []
    for step in range(max(BUDGETS)):
        if step < 4 or policy == 'random':
            index = order[step]
        else:
            if policy == 'bridge':
                score = leverage(x, y, taken)
            elif policy == 'uncertain':
                model = fit(method, x[taken], y[taken], np.asarray(answers), prior)[0]
                score = -abs(predict(method, model, x, y))
            else:
                raise ValueError('bad policy')
            score[taken] = -np.inf
            index = order[np.argmax(score[order])]
        taken.append(int(index))
        answers.append(ask(int(index)))
        if step+1 in BUDGETS:
            models.append(fit(method, x[taken], y[taken], np.asarray(answers), prior)[0])
    require(len(set(taken)) == max(BUDGETS), 'duplicate purchase')
    return models, taken


def count_components(code):
    # Diagnostic only, computed after all queries.
    groups = list(range(12))
    for value in code:
        source, dest = groups[value//6], groups[value%6+6]
        groups = [dest if g == source else g for g in groups]
    return len(set(groups))


def trial(seed, ly, ty, lesson, exams, detailed):
    source, target, exam = examples(seed,0,ly,False), examples(seed,1,ly,False), examples(seed,1,ty,True)
    require(not set(target[2]) & set(exam[2]), 'target overlap')
    sx, sy = values(lesson,source[0],0)
    x,y = values(lesson,target[0],1)
    output = {}
    for k,name in enumerate(TASKS):
        # Both transfer and no-transfer receive the same model family.
        method = 'factor' if name == 'opposite' else 'ordered'
        prior = fit(method,sx[:SOURCE],sy[:SOURCE],source[1][k,:SOURCE])[1]
        scores = {}
        for arm in (('bridge','random','uncertain','transfer') if detailed else ('bridge','transfer')):
            models, ids = acquire(x, y, target[1][k].__getitem__, method,
                                  'bridge' if arm == 'transfer' else arm, [seed,k,921],
                                  prior if arm == 'transfer' else None)
            scores[arm] = dict(curve=[[hits(method, model, *values(test,exam[0],1), exam[1][k])
                                       for test in exams] for model in models],
                               distinct=len(set(target[2][ids[:16]])),
                               components=count_components(target[2][ids[:16]]))
        output[name] = dict(positive=int((exam[1][k]>0).sum()), arms=scores)
    return output
