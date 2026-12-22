"""Private experts and experimental consolidation. Predictions confer no authority."""
from random import Random

import numpy as np

from .course11r import inputs
from .curiosity11q import _LIMITS
from .school10 import digest, require


def invent(key, memory, eligible, count=64):
    """Change one coordinate of an imagined analogue of a real episode."""
    rng = Random(key)
    pairs, used = [], set()
    for attempt in range(1, count*1000+1):
        a = list(rng.choice(memory))
        for i in rng.sample(range(len(a)), 2):
            lo, hi = _LIMITS[i]
            a[i] = -a[i] if i == 3 else rng.randint(lo, hi)
        field = rng.randrange(len(a))
        b = a.copy()
        lo, hi = _LIMITS[field]
        b[field] = -a[field] if field == 3 else rng.randint(lo, hi)
        x, y = tuple(a), tuple(b)
        if x == y or x in used or y in used or not eligible(x) or not eligible(y):
            continue
        pairs.append((x, y))
        used.update((x, y))
        if len(pairs) == count:
            return pairs, attempt
    raise RuntimeError('counterfactual search exhausted')


def propose(key, memory, eligible, experts, norm):
    """Commit to all candidate forecasts before any simulator reply."""
    pairs, attempts = invent(key, memory, eligible)
    z = inputs([x for pair in pairs for x in pair], norm)
    raw = np.stack([m.predict(z) for m in experts], axis=1).reshape(len(pairs), 2, -1, 2)
    votes = raw[:, :, :, 0] >= .5
    p = votes.mean(axis=2)
    difference = (p*(1-p)).sum(axis=1)
    confidence = np.abs(raw[:, :, :, 0]-.5).mean(axis=(1, 2))
    consensus = (votes == votes[:, :, :1]).all(axis=(1, 2))
    order = np.argsort(-difference, kind='stable').tolist()
    draw = Random(key+'/blind').sample(order, 8)
    free = [j for j in order if j not in draw]
    uncertain = sorted([j for j in free if consensus[j]], key=lambda j: confidence[j])[:4]
    focus = [j for j in free if j not in uncertain][:8]
    rest = [j for j in free if j not in uncertain+focus]
    ids = focus+uncertain+Random(key+'/explore').sample(rest, 16-len(focus+uncertain))
    chosen = ids+draw
    require(len(set(chosen)) == 24, 'non-disjoint comparisons')
    receipt = digest([key, pairs, (raw >= .5).astype(int).tolist(), chosen])
    return dict(pairs=[pairs[j] for j in chosen], receipt=receipt, attempts=attempts,
                forecasts=raw[chosen], reserved=len(uncertain))


def verified(plan, answers):
    """No learning from missing, additional, or non-binary answers."""
    labels = np.asarray(answers)
    require(labels.shape == (2*len(plan['pairs']), 2) and np.isin(labels, (0, 1)).all(),
            'incomplete simulator response')
    return labels


def paired(predictions, y):
    return ((predictions >= .5) == y).all(axis=1).reshape(-1, 2).all(axis=1)


def distill(y, probabilities):
    """Retain the simulator's correction at every rejected forecast."""
    good = ((probabilities >= .5) == y).all(axis=1, keepdims=True)
    return np.where(good, .7*y+.3*probabilities, y)


def closest(models, child, anchors):
    """Centered kernel alignment with shared, unlabeled inputs."""
    def gram(model):
        h = model.hidden(anchors)[1]
        h = h-h.mean(axis=0)
        g = h @ h.T
        return g/max(float(np.linalg.norm(g)), 1.e-12)
    target = gram(child)
    scores = [float((gram(m)*target).sum()) for m in models]
    return int(np.argmax(scores)), max(scores)


def admit(child, parent, ordinary, contrasts):
    x, y = ordinary
    now = ((child.predict(x) >= .5) == y).all(axis=1)
    old = ((parent.predict(x) >= .5) == y).all(axis=1)
    a, b = contrasts
    new_pairs = paired(child.predict(a), b)
    old_pairs = paired(parent.predict(a), b)
    # A rare new success can merit a specialist even at an ordinary loss.
    return bool(now.sum() > old.sum() or (new_pairs & ~old_pairs).any())


def learn_student(student, records, j, mode):
    """Consolidate in a separate context network. No writes to any expert."""
    record = records[j]
    def teach(source, xy, soft=False):
        x, y = xy
        if soft:
            y = distill(y, source['teacher'])
        student.train((x, [source['cue']]), y, np.zeros_like(y), lr=.002)
    for xy in record['lessons']:
        teach(record, xy)
    if mode == 'wake':
        return
    if mode == 'repeat':
        for xy in record['lessons']:
            teach(record, xy)
        return
    if mode == 'rotate':
        for k in range(5):
            old = records[(j-k-1) % (j+1)]
            teach(old, old['lessons'][k])
        return
    require(mode in ('dream', 'hard', 'random'), 'unknown practice')
    partner = record['near'] if mode != 'random' else record['other']
    for i in (j, partner, j, j//2, partner):
        previous = records[i]
        teach(previous, previous['dream'], mode != 'hard')


def guard(student, models, records):
    """Require preservation for each episode on disjoint internal checks."""
    lost = gained = 0
    for model, record in zip(models, records, strict=True):
        for kind in ('ordinary', 'rare'):
            x, y = record[kind]
            a = model.predict(x)
            b = student.predict(student.inputs(x, [record['cue']])[0])
            def score(v):
                if kind == 'ordinary':
                    return ((v >= .5) == y).all(axis=1)
                return paired(v, y)
            old, new = score(a), score(b)
            lost += int((old & ~new).sum())
            gained += int((new & ~old).sum())
    return dict(reversible=True, accepted=lost == 0, lost=lost, gained=gained)
