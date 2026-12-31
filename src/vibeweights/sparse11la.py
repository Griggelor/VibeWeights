"""Sparse signed transfer and a separate, local-feature-only student experiment."""
import numpy as np


def _unique(values, axis):
    best = values.max(axis=axis, keepdims=True)
    mask = (values == best) & (best > 0)
    return mask & (mask.sum(axis=axis, keepdims=True) == 1)


def shortlist(matrix):
    """One local nominee per sign per donor, then one donor per sign per target."""
    if (type(matrix) is not np.ndarray or matrix.ndim != 2 or len(matrix) < 2
            or matrix.dtype.kind != 'i' or (matrix.size and
            (int(matrix.min()) < -32768 or int(matrix.max()) > 32768))):
        raise ValueError('invalid signed projection')
    values = matrix.astype(np.int64)
    if not values.size:
        return values, values.copy()
    proposed = values * (_unique(values, 0) | _unique(-values, 0))
    return proposed, _elect(proposed)


def _elect(proposed):
    if not proposed.size:
        return proposed.copy()
    return proposed * (_unique(proposed, 1) | _unique(-proposed, 1))


def project(lessons, bank):
    """Return local, canonical rows, dense KQ, KQ single and the two LA stages."""
    from . import projection11kq as kq
    controls = kq.learn(lessons, bank, ('project', 'single'))
    own = kq.unit(kq.ridge(lessons))
    rows = kq._rows(bank, own)
    proposed, selected = shortlist(controls['project'][1])
    return own, rows, controls, proposed, selected


def compile_head(own, rows, selected):
    from .projection11kq import _compile
    return _compile(own, rows, selected)


def remove(proposed, selected, index):
    """Fix the other incumbents or allow their competitors to replace a lost row."""
    if type(index) is not int or not 0 <= index < proposed.shape[1]:
        raise ValueError('unknown donor')
    if not np.array_equal(selected, _elect(proposed)):
        raise ValueError('incompatible election')
    surviving = selected.copy()
    surviving[:, index] = 0
    eligible = proposed.copy()
    eligible[:, index] = 0
    return surviving, _elect(eligible)


def _check(examples, head):
    if (type(examples) is not np.ndarray or examples.ndim != 3 or not examples.size
            or len(examples) < 2 or examples.dtype.kind != 'i'
            or int(examples.min()) < 0 or int(examples.max()) > 1024
            or not examples.any(axis=-1).all()):
        raise ValueError('invalid local examples')
    if (type(head) is not np.ndarray or head.shape != examples.shape[::2]
            or head.dtype.kind != 'i' or int(head.max()) > 32768 or int(head.min()) < -32768):
        raise ValueError('incompatible head')


def _fit(examples, teacher=None, previous=None):
    """Regularized least squares in the local span, with optional residual update."""
    c, n, d = examples.shape
    x = examples.reshape(c*n, d).astype(float)
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    y = np.eye(c).repeat(n, axis=0)
    if teacher is not None and teacher.any():
        # The first two examples trained the teacher and get only hard labels.
        fresh = np.tile(np.arange(n) >= 2, c)
        evidence = np.maximum(0, x[fresh] @ teacher.astype(float).T)
        mass = evidence.sum(axis=1, keepdims=True)
        soft = np.divide(evidence, mass, out=y[fresh].copy(), where=mass > 0)
        y[fresh] = (y[fresh] + soft) / 2
    prior = np.zeros((c, d)) if previous is None else previous.astype(float)/32768
    residual = y - x @ prior.T
    weights = prior + (x.T @ np.linalg.solve(x @ x.T + np.eye(len(x)), residual)).T
    norms = np.linalg.norm(weights, axis=1, keepdims=True)
    return np.rint(32768 * weights / np.where(norms > 0, norms, 1)).astype(np.int64)


def student(examples, teacher):
    """New regression from local inputs, never a copy or warm start of a teacher."""
    _check(examples, teacher)
    if examples.shape[1] != 6:
        raise ValueError('expected two initial examples and two new pairs')
    return _fit(examples, teacher=teacher)


def advance(previous, lesson):
    """The entire post-withdrawal interface. No teacher, responses or old examples."""
    _check(lesson, previous)
    if lesson.shape[1] != 2:
        raise ValueError('expected one pair per class')
    return _fit(lesson, previous=previous)


def _resume():
    """Private isolated worker. The only protocol members are students and new lessons."""
    import sys
    from io import BytesIO
    with np.load(BytesIO(sys.stdin.buffer.read()), allow_pickle=False) as data:
        if sorted(data.files) != ['lessons', 'students']:
            raise ValueError('unexpected continuation input')
        heads, lessons = data['students'], data['lessons']
    if heads.ndim != 3 or not len(heads) or lessons.ndim != 3 or lessons.shape[1] != 20:
        raise ValueError('unexpected continuation schedule')
    history = []
    for batch in np.split(lessons, 10, axis=1):
        heads = np.stack([advance(w, batch) for w in heads])
        history.append(heads)
    if any(name.startswith('vibeweights') for name in sys.modules):
        raise RuntimeError('training package loaded in continuation')
    output = BytesIO()
    np.save(output, np.stack(history), allow_pickle=False)
    sys.stdout.buffer.write(output.getvalue())


if __name__ == '__main__':
    _resume()
