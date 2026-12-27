"""Fixed lexical holdouts. No target, topic or split is passed to the encoder."""
import numpy as np


WORDS = {
    'temperature': ('cold chilly freezing icy', 'hot warm boiling scorching',
                    'frigid cool wintry', 'torrid sweltering heated'),
    'speed': ('slow sluggish gradual leisurely', 'fast quick rapid swift',
              'plodding unhurried crawling', 'speedy brisk hasty'),
    'size': ('tiny small little miniature', 'large big huge giant',
             'minuscule petite compact', 'massive immense enormous'),
    'volume': ('quiet soft silent faint', 'loud noisy booming deafening',
               'hushed muted subdued', 'blaring thunderous raucous'),
}


def _unit(a):
    a = a.astype(np.float64, copy=False)
    norms = np.linalg.norm(a, axis=-1, keepdims=True)
    return np.divide(a, norms, out=np.zeros_like(a), where=norms > 0)


def _chars(words):
    rows = []
    vocab = {}
    for word in words:
        s = '^' + word + '$'
        rows.append([vocab.setdefault(s[i:i+n], len(vocab))
                     for n in (2, 3) for i in range(len(s)-n+1)])
    return np.stack([np.bincount(r, minlength=len(vocab)) for r in rows])


def _checked(a, shape):
    if (not isinstance(a, np.ndarray) or a.shape != shape
            or a.dtype != np.float32 or not np.isfinite(a).all()):
        raise ValueError(f'expected finite FP32 features {shape}')
    return a.copy()


def _features(words, embed, transform):
    x = np.stack([_checked(embed(w), (2048,)) for w in words])
    rms = (_unit(x) * np.sqrt(2048)).astype(np.float32)
    y = _checked(transform(rms.copy()), x.shape)
    with np.errstate(over='raise', invalid='raise'):
        return {'word': np.eye(len(words)), 'chars': _chars(words),
                'embedding': x, 'mlp': y, 'residual': rms + y}


def _fit(train):
    # [topic, eight examples, dimensions], negative examples first.
    centers = _unit(train.reshape(4, 2, 4, -1).mean(axis=2))
    return centers[:, 1] - centers[:, 0]


def _predict(heads, test):
    scores = np.einsum('td,tnd->tn', heads, test)
    return np.where(np.abs(scores) <= 1e-10, 0, np.sign(scores))


def _counts(pred):
    correct = pred == [-1, -1, -1, 1, 1, 1]
    hits, ties = int(correct.sum()), int((pred == 0).sum())
    return dict(hits=hits, ties=ties, points=hits + ties/2,
                topic_hits=correct.sum(axis=1).tolist())


def _control(train, test):
    rng = np.random.Generator(np.random.PCG64(1103))
    scores = []
    for _ in range(64):
        fit = np.stack([rng.permutation(t) for t in train])
        held = np.stack([rng.permutation(t) for t in test])
        scores.append(_counts(_predict(_fit(fit), held))['points'])
    return dict(mean=round(float(np.mean(scores)), 3),
                q95=float(np.quantile(scores, .95, method='higher')))


def run(embed, transform):
    """Call embed on 56 words and transform on one batch. See docs/PT11CS_PLAN.md."""
    words = sorted(w for groups in WORDS.values() for g in groups for w in g.split())
    if len(set(words)) != len(words) or len(words) != 56:
        raise ValueError('invalid word inventory')
    features = _features(words, embed, transform)
    ids = {w: i for i, w in enumerate(words)}
    rows = np.array([[ids[w] for g in groups for w in g.split()] for groups in WORDS.values()])
    result = {}
    for name, a in features.items():
        data = _unit(a)[rows]
        train, test = data[:, :8], data[:, 8:]
        head = _fit(train)
        pred = _predict(head, test)
        if not np.array_equal(_predict(_fit(train[:, ::-1]), test), -pred):
            raise ArithmeticError('role inversion violated')
        result[name] = _counts(pred)
        if name in ('word', 'chars'):
            continue
        if name == 'embedding':
            old = head
        row = result[name]
        row['permuted'] = _control(train, test)
        row['previous_topic'] = _counts(_predict(np.roll(head, 1, axis=0), test))
        if name != 'embedding':
            row['old_head'] = _counts(_predict(old, test))
        row['signal'] = row['points'] > max(result['word']['points'],
                                           result['chars']['points'], row['permuted']['q95'])
        if name != 'embedding':
            row['added_value'] = row['signal'] and row['points'] > result['embedding']['points']
    return dict(fit=32, test=24, topics=list(WORDS), role_swap=True, paths=result)
