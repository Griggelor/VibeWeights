"""A growing per-route language model learns the reliability of its own forecasts."""
import re
import numpy as np
from .school10 import require


def tokens(text):
    words = re.findall('[a-zäöüß]+', text.lower())
    words = [w for w in words if w not in ('bitte', 'ort', 'im', 'für', 'gilt', 'hier', 'jetzt')]
    require(len(words) == 2, 'expected a context and a verb')
    return sorted(words)+[' '.join(sorted(words))]


class Reader:
    """One sparse logistic error predictor per route, extended on demand."""
    def __init__(self, state=None):
        self.rows = {} if state is None else {k:np.array(v, float) for k, v in state.items()}
        require(all(v.ndim == 1 and np.isfinite(v).all() for v in self.rows.values()), 'invalid reader')

    def state(self):
        return {k:v.tolist() for k, v in self.rows.items()}

    def risk(self, sentence, n):
        z = np.zeros(n)
        if sentence:
            for word in tokens(sentence):
                w = self.rows.get(word, ())
                require(len(w) <= n, 'invalid route history')
                z[:len(w)] += w
        return 1/(1+np.exp(-np.clip(z, -18, 18)))

    def learn(self, sentence, p, y):
        require(p.ndim == 2 and len(p) == len(y) > 0 and np.isin(y, [0, 1]).all(), 'bad feedback')
        loss = ((p >= .5) != y[:, None]).mean(axis=0)
        n = len(loss)
        delta = loss-self.risk(sentence, n)
        for word, rate in zip(tokens(sentence), (.4, .4, 2.4)):
            w = self.rows.get(word, np.zeros(0))
            self.rows[word] = np.pad(w, (0, n-len(w)))+rate*delta


def question(p, cost, used, count=2):
    """Sort by variance across credible predictions, before any teacher response."""
    require(p.ndim == 2 and p.shape[1] == len(cost) and len(p)-len(used) >= count > 0,
            'question budget')
    weights = np.exp(-10*(cost-np.min(cost)))
    weights /= weights.sum()
    variance = (p*p) @ weights-(p @ weights)**2
    variance[used] = -1
    return np.argsort(-variance.round(12), kind='stable')[:count].tolist()


def ask(prior, pool, reply, strategy, random):
    """The host callback accepts only registered indices. No exam argument."""
    cost = prior.copy()
    ids, answers = [], []
    for k in (0, 2):
        if strategy == 'repeat':
            extra = [k, k+1]
        elif strategy == 'random':
            extra = random[k:k+2]
        else:
            extra = [i+4 for i in question(pool[4:], cost, [i-4 for i in ids])]
        require(len(extra) == 2 and len(set(ids+extra)) == k+2, 'duplicated cue')
        ids.extend(extra)
        answers.extend(reply(extra))
        y = np.array(answers)
        loss = ((pool[ids]-y[:, None])**2).mean(axis=0)
        cost = (2*prior+len(ids)*loss)/(2+len(ids))
    return int(np.argmin(cost.round(12))), ids, answers, int(np.argmin(loss.round(12)))
