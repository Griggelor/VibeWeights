"""Read-only end-of-course counterfactual for AC private paths.

The shared fit uses only unlabeled inputs and stock outputs. This is a diagnostic,
not a replacement model; the caller retains the original state.
"""
import numpy as np
from .learning11ac import apply, extend
from .lesson11ab import Reader


def _score(a, b, y):
    a, b = np.asarray(a) >= .5, np.asarray(b) >= .5
    y = np.asarray(y)
    return dict(n=int(len(y)), original=int((a == y).sum()), merged=int((b == y).sum()),
                lost=int(((a == y) & (b != y)).sum()),
                gained=int(((a != y) & (b == y)).sum()),
                changed=int((a != b).sum()))


def _numeric_count(value):
    if isinstance(value, dict):
        return sum(_numeric_count(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return sum(_numeric_count(v) for v in value)
    return int(isinstance(value, (int, float, np.number)) and not isinstance(value, bool))


def inspect(state, origins, draw, texts):
    """Return a JSON-compatible proposal and individual counterfactual panels.

    ``draw(task, n, key)`` must return independent, deterministic panels for
    distinct keys. Route indices in this report are private-path indices;
    language choices are absolute column indices including stock columns.
    """
    paths = state['paths']
    if len(paths) < 2 or len(origins) != len(paths):
        raise ValueError('at least two paths and one origin per path required')
    x, old, _ = draw(origins[0], 192, 'fit')
    x, old = np.asarray(x), np.asarray(old)
    base = extend(x, old, paths)
    yfit = base[:, old.shape[1]:]
    centered = yfit - yfit.mean(axis=0)
    norms = np.linalg.norm(centered, axis=0)
    corr = np.abs(centered.T @ centered) / np.maximum(norms[:, None]*norms[None, :], 1.e-12)
    ii, jj = np.triu_indices(len(paths), 1)
    k = int(np.argmax(corr[ii, jj].round(12)))
    pair = [int(ii[k]), int(jj[k])]
    z = np.column_stack((np.ones(len(x)), x, old))
    coef = np.linalg.lstsq(z, yfit[:, pair], rcond=1.e-8)[0]
    u, s, vt = np.linalg.svd(coef, full_matrices=False)
    sign = -1 if vt[0, 0] < 0 else 1
    shared, heads = sign*u[:, 0]*s[0], sign*vt[0]
    # Conservative structural reachability: neural paths consume all earlier
    # columns; expert paths consume x only; other kinds name one source.
    width = old.shape[1]
    reached = set(pair)
    for i, path in enumerate(paths):
        if i in reached:
            continue
        kind = path['kind']
        if kind in ('short', 'long'):
            dependent = any(j < i for j in reached)
        elif kind == 'expert':
            dependent = False
        else:
            dependent = path['source'] - width in reached
        if dependent:
            reached.add(i)
    downstream = sorted(reached - set(pair))
    panels = []
    for i in pair:
        panels.append(('birth', i, origins[i], 64, 'birth/%d' % i))
    for i in downstream:
        panels.append(('downstream', i, origins[i], 32, 'downstream/%d' % i))
    for i, (task, text) in enumerate(texts):
        panels.append(('language', i, task, 32, 'language/%d' % i))
    # One forward pass for all panels avoids repeating network evaluation.
    batches = [draw(task, n, key) for _, _, task, n, key in panels]
    allx = np.concatenate([np.asarray(v[0]) for v in batches])
    allold = np.concatenate([np.asarray(v[1]) for v in batches])
    original = extend(allx, allold, paths)
    merged = np.empty_like(original)
    merged[:, :width] = allold
    scalar = np.column_stack((np.ones(len(allx)), allx, allold)) @ shared
    for i, path in enumerate(paths):
        if i in pair:
            p = np.clip(scalar*heads[pair.index(i)], 0., 1.)
        else:
            p = apply(path, allx, merged[:, :width+i])
        merged[:, width+i] = p
    reader = Reader(state['reader'])
    results = {'birth': [], 'downstream': [], 'language': []}
    offset = 0
    for (kind, i, task, n, _), batch in zip(panels, batches):
        sl = slice(offset, offset+n)
        offset += n
        if kind == 'language':
            text = texts[i][1]
            choice = int(np.argmin(reader.risk(text, original.shape[1]).round(12)))
            route = choice
            record = dict(task=task, text=text, choice=choice,
                          exposed=bool(choice >= width and choice-width in reached))
        else:
            route = width+i
            record = dict(path=i, task=task)
        record.update(_score(original[sl, route], merged[sl, route], batch[2]))
        results[kind].append(record)
    return dict(pair=pair, correlation=float(corr[pair[0], pair[1]]),
                proposal=dict(shared=shared.tolist(), heads=heads.tolist()),
                parameters=dict(original=_numeric_count([paths[i] for i in pair]),
                                shared=int(shared.size+heads.size)),
                exposure=dict(downstream_paths=downstream, reachable_paths=sorted(reached),
                              language_choices=sum(v['exposed'] for v in results['language'])),
                panels=results)
