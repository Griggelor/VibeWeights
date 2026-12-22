"""Bounded, task-agnostic search for reusable numerical expressions.

Each observation is (anonymous feature vector, observed numeric result).  The
host, not this learner, determines which observations are verified. No task
identities, field meanings, oracle, or examination data enter this module.
"""
import numpy as np


def evaluate(expr, x):
    op = expr[0]
    if op == 'x':
        return x[:, expr[1]]
    if op == 'one':
        return np.ones(len(x))
    a = evaluate(expr[1], x)
    if op == 'abs':
        return np.abs(a)
    if op == 'pos':
        return np.maximum(a, 0)
    if op == 'step':
        return (a >= 0).astype(float)
    b = evaluate(expr[2], x)
    return {'+': lambda: a+b, '-': lambda: a-b, '*': lambda: a*b}[op]()


def _matrix(rows):
    x = np.asarray([r[0] for r in rows], dtype=float)
    y = np.asarray([r[1] for r in rows], dtype=float)
    if x.ndim != 2 or not len(x) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('finite nonempty observations required')
    return x, y


def _fit(features, x, y, limit):
    values = np.column_stack([evaluate(e, x) for e in features])
    chosen, residual = [], y.copy()
    for _ in range(min(limit, len(features))):
        norms = np.linalg.norm(values, axis=0)
        scores = np.abs(values.T @ residual) / np.maximum(norms, 1e-12)
        scores[chosen] = -1
        idx = int(np.argmax(scores))
        if scores[idx] < 1e-9:
            break
        chosen.append(idx)
        coef = np.linalg.lstsq(values[:, chosen], y, rcond=None)[0]
        residual = y - values[:, chosen] @ coef
    if not chosen:
        return [], []
    return [features[i] for i in chosen], coef.tolist()


def predict(model, rows):
    x = np.asarray(rows, dtype=float)
    if not model['expressions']:
        return np.zeros(len(x))
    return np.column_stack([evaluate(e, x) for e in model['expressions']]) @ model['coefficients']


def search(tasks, probes, depth=2, beam=10, terms=6):
    """Search common candidate features, selecting each readout on probe error.

    Shared beam is scored jointly across tasks; each task has its own readout.
    Probes select a stage, never enter coefficient fitting. Candidate and beam
    limits make work and memory bounded independently of input values.
    """
    if not tasks or len(tasks) != len(probes) or depth not in range(4) or not 1 <= beam <= 20 or not 1 <= terms <= 10:
        raise ValueError('invalid search budget')
    train = [_matrix(t) for t in tasks]
    valid = [_matrix(t) for t in probes]
    width = train[0][0].shape[1]
    if any(x.shape[1] != width for x, _ in train+valid):
        raise ValueError('inconsistent width')
    base = [('one',)] + [('x', i) for i in range(width)]
    features, frontier, seen = list(base), list(base), set(base)
    best = [None] * len(tasks)
    stages = []
    for stage in range(depth+1):
        residuals = []
        for k, ((x, y), (px, py)) in enumerate(zip(train, valid)):
            expr, coef = _fit(features, x, y, terms)
            model = dict(expressions=expr, coefficients=coef)
            residuals.append(y-predict(model, x))
            error = float(np.mean((predict(model, px)-py)**2))
            if best[k] is None or error < best[k][0]-1e-10:
                best[k] = (error, model, stage)
        stages.append(len(features))
        if stage == depth:
            break
        candidates = []
        def add(e):
            if e not in seen:
                seen.add(e)
                candidates.append(e)
        for a in frontier:
            for op in ('abs', 'pos', 'step'):
                add((op, a))
            for b in features:
                add(('+', a, b))
                add(('-', a, b))
                add(('-', b, a))
                add(('*', a, b))
        scores = np.zeros(len(candidates))
        for (x, _), residual in zip(train, residuals):
            mat = np.column_stack([evaluate(e, x) for e in candidates])
            norms = np.linalg.norm(mat, axis=0)
            scores += np.abs(mat.T @ residual) / np.maximum(norms, 1e-12) / max(np.linalg.norm(residual), 1e-12)
        order = sorted(range(len(candidates)), key=lambda i: (-scores[i], i))[:beam]
        frontier = [candidates[i] for i in order]
        features.extend(frontier)
    return dict(models=[v[1] for v in best], probe_mse=[v[0] for v in best],
                selected_stages=[v[2] for v in best], library=features,
                stage_sizes=stages)


def nodes(expr):
    return 1 if expr[0] in ('x', 'one') else 1 + sum(nodes(e) for e in expr[1:] if isinstance(e, (tuple, list)))


def unique_nodes(models):
    found = set()
    def visit(e):
        e = tuple(e)
        # JSON-restored child expressions may be lists.
        e = tuple(tupleize(v) for v in e)
        found.add(e)
        for v in e[1:]:
            if isinstance(v, tuple):
                visit(v)
    def tupleize(v):
        return tuple(tupleize(t) for t in v) if isinstance(v, (tuple, list)) else v
    for model in models:
        for expr in model['expressions']:
            visit(expr)
    return len(found)
