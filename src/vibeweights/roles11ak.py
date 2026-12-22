"""Learn transferable relationships from example pairs. No task key reaches fitting."""
import numpy as np
from .course11aj import BUDGETS

# Teacher-only vocabulary. Rows correspond to pictures, acceleration and rotation.
RANK = np.array([[0, 2, 3, 5, 4, 1], [3, 1, 4, 0, 5, 2], [4, 2, 0, 3, 1, 5]])
GROUP = np.array([[0, 0, 1, 1, 1, 0], [1, 1, 1, 0, 0, 0], [1, 0, 1, 0, 1, 0]])
METHODS = ('symmetric', 'ordered', 'factor')


def examples(seed, domain, labels, exam):
    rng = np.random.default_rng([seed, domain, int(exam), 111])
    grid = np.array([(i, j) for i in range(6) for j in range(6)
                     if ((i+j+domain) % 3 == 0) == exam])
    # Permuted full passes prevent omitting rare combinations by chance.
    n = 256 if exam else 128
    pairs = np.concatenate([rng.permutation(grid) for _ in range(1+n//len(grid))])[:n]
    a, b = pairs.T
    i, j = domain, domain+1
    ids = [np.array([rng.choice(np.flatnonzero(labels[c] == k)) for k in yy])
           for c, yy in ((i, a), (j, b))]
    truth = [RANK[i, a] < RANK[j, b], RANK[i, a] > RANK[j, b], GROUP[i, a] == GROUP[j, b]]
    return ids, np.array(truth, float)*2-1, (a+2*b) % 3, a*6+b


def ridge(x, y, prior=None):
    target = np.zeros(x.shape[1]) if prior is None else prior
    return np.linalg.solve(x.T@x + np.eye(x.shape[1]), x.T@y + target)


def fit(kind, x, y, label, prior=None):
    if kind == 'symmetric':
        a = ridge(np.column_stack((x+y, abs(x-y), x*y)), label, prior)
        return a, a
    if kind == 'ordered':
        # The common subject changes sides. A difference transfers with reversed sign.
        center = None if prior is None else np.r_[prior, np.zeros(y.shape[1])]
        a = ridge(np.column_stack((x, y)), label, center)
        return a, -a[x.shape[1]:]
    if kind != 'factor':
        raise ValueError('unknown method')
    # A proposed latent attribute per role from observed residual structure.
    # Sign ambiguity is harmless since both factors flip together.
    u, _, _ = np.linalg.svd((x.T*label)@y, full_matrices=False)
    left = u[:, 0]*np.sqrt(x.shape[1]) if prior is None else prior
    for _ in range(10):
        right = ridge(y*(x@left)[:, None], label)
        left = ridge(x*(y@right)[:, None], label, prior)
    return (left, right), right


def predict(kind, model, x, y):
    if kind == 'factor':
        return (x@model[0])*(y@model[1])
    if kind == 'symmetric':
        return np.column_stack((x+y, abs(x-y), x*y))@model
    return np.column_stack((x, y))@model


def hits(kind, model, x, y, label):
    return int(np.count_nonzero((predict(kind, model, x, y) >= 0) == (label > 0)))


def select(x, y, label, folds):
    scores = {}
    for kind in METHODS:
        count = 0
        for f in range(3):
            use = folds != f
            model, _ = fit(kind, x[use], y[use], label[use])
            count += hits(kind, model, x[~use], y[~use], label[~use])
        scores[kind] = count
    kind = max(scores, key=scores.get)
    return kind, fit(kind, x, y, label)[1], scores


def task(k, source, target, exam, teaching, tests):
    def pair(values, index, domain):
        return values[domain][index[0]], values[domain+1][index[1]]
    x, y = pair(teaching, source[0], 0)
    kind, prior, cv = select(x, y, source[1][k], source[2])
    a, b = pair(teaching, target[0], 1)
    labels = target[1][k]
    observations = [pair(v, exam[0], 1) for v in tests]
    truth = exam[1][k]
    output = dict(method=kind, cv=cv, baseline=int((truth > 0).sum()))
    for name, start in [('warm', prior), ('cold', None)]:
        curve = []
        for n in BUDGETS:
            model, _ = fit(kind, a[:n], b[:n], labels[:n], start)
            curve.append([hits(kind, model, *obs, truth) for obs in observations])
        output[name] = curve
        if name == 'warm':
            p, q = observations[0]
            output['swapped'] = hits(kind, model, q, p, truth)
    output['fixed'] = {m: hits(m, fit(m, a, b, labels)[0], *observations[0], truth) for m in METHODS}
    return output


def evaluate(seed, lesson_labels, test_labels, teaching, tests):
    source = examples(seed, 0, lesson_labels, False)
    target = examples(seed, 1, lesson_labels, False)
    exam = examples(seed, 1, test_labels, True)
    if set(target[3]) & set(exam[3]):
        raise ValueError('leaked combination')
    return {name: task(k, source, target, exam, teaching, tests)
            for k, name in enumerate(('less', 'greater', 'group'))}
