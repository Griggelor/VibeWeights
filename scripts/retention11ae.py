"""Read-only retention audit for a before/after first-block pair.

Each task receives the same 32 held-out cases in both states.  A language
choice is Reader.risk's unaided argmin among the routes in that state; no
questions, proposals, labels or training are supplied to the reader.  Rare
routes are up to three private routes selected at most once by the pre-block
reader across 43 old texts, ordered by usage count and then route index.
Dependent routes are pre-existing routes that directly or transitively use a
rare route; short/long models consume all preceding routes, experts none.
Routes are evaluated on their own origin's cases.  The random control uses a
separate task 43 draw.  Results count paired losses and gains and include the
number of paired changes.
"""
import numpy as np

from course11ad import require
from teaching11ad import phrase
from vibeweights.learning11ac import extend
from vibeweights.lesson11ab import Reader

N = 32


def _summary(before, after):
    before, after = np.asarray(before, dtype=bool), np.asarray(after, dtype=bool)
    delta = after.astype(float) - before.astype(float)
    return dict(n=int(len(delta)), b=int(before.sum()), a=int(after.sum()),
                loss=int((before & ~after).sum()), gain=int((~before & after).sum()))


def audit(t, before, after, origins):
    """Return compact JSON-ready counts; never modify states, lineage or teacher.

    ``origins[i]`` is the task ID that created ``before['paths'][i]``.
    Raw route comparisons match by route index; absent after-routes are counted
    in ``missing`` and omitted from paired accuracy counts. ``changed`` counts
    pre-existing routes whose raw predictions differ on their own origin panel.
    Deterministic keys make repeated audits paired and reproducible.
    """
    paths = before['paths']
    require(len(origins) == len(paths), 'missing path origins')
    require(all(isinstance(k, int) and 0 <= k < 44 for k in origins), 'invalid origin')

    # One held-out draw per task, shared by every route and both states.
    task_ids = sorted(set(range(43)) | set(origins))
    panels = [t.draw(k, N, f'retention11ae/task/{k}') for k in task_ids]
    x = np.vstack([v[0] for v in panels])
    old = np.vstack([v[1] for v in panels])
    y = np.vstack([v[2] for v in panels]).astype(bool)
    offset = {k: i for i, k in enumerate(task_ids)}
    stock = old.shape[1]
    pre = extend(x, old, paths).reshape(len(task_ids), N, -1)
    post = extend(x, old, after['paths']).reshape(len(task_ids), N, -1)
    readers = Reader(before['reader']), Reader(after['reader'])
    usage = [0] * len(paths)
    for k in range(43):
        pick = int(readers[0].risk(phrase(t.names[k], 2), pre.shape[2]).round(12).argmin())
        if pick >= stock:
            usage[pick - stock] += 1
    roots = sorted((i for i in range(len(paths)) if usage[i] <= 1),
                   key=lambda i: (usage[i], i))[:3]
    rare = set(roots)

    dependent = set()
    influenced = set(rare)
    for i, path in enumerate(paths):
        kind = path['kind']
        if kind in ('short', 'long'):
            uses = bool(influenced.intersection(range(i)))
        elif kind == 'expert':
            uses = False
        else:
            uses = path['source'] - stock in influenced
        if uses and i not in rare:
            dependent.add(i)
        if uses:
            influenced.add(i)

    def routes(indices):
        b, a = [], []
        changed = missing = 0
        for i in sorted(indices):
            col = stock + i
            if col >= post.shape[2]:
                missing += 1
                continue
            j = offset[origins[i]]
            pb, pa = pre[j, :, col], post[j, :, col]
            changed += int(not np.array_equal(pb, pa))
            b.extend((pb >= .5) == y[j])
            a.extend((pa >= .5) == y[j])
        result = _summary(b, a)
        result.update(routes=len(indices), changed=changed, missing=missing)
        return result

    def language(ids):
        b, a = [], []
        for k in ids:
            j = offset[k]
            text = phrase(t.names[k], 2)
            ib = int(readers[0].risk(text, pre.shape[2]).round(12).argmin())
            ia = int(readers[1].risk(text, post.shape[2]).round(12).argmin())
            b.extend((pre[j, :, ib] >= .5) == y[j])
            a.extend((post[j, :, ia] >= .5) == y[j])
        return _summary(b, a)

    # Task 43 has random labels and is deliberately disjoint from old tasks.
    xx, oo, yy = t.draw(43, N, 'retention11ae/random-control')
    q, r = extend(xx, oo, paths), extend(xx, oo, after['paths'])
    text = phrase(t.names[43], 2)
    ib = int(readers[0].risk(text, q.shape[1]).round(12).argmin())
    ia = int(readers[1].risk(text, r.shape[1]).round(12).argmin())
    control = _summary((q[:, ib] >= .5) == yy, (r[:, ia] >= .5) == yy)
    result = dict(rare=routes(rare), dependent=routes(dependent),
                  known=language(range(12)), old=language(range(12, 36)),
                  revised=language(range(36, 40)), recent=language(range(40, 43)),
                  random=control)
    result['rare']['ids'] = roots
    result['rare']['uses'] = [usage[i] for i in roots]
    return result
