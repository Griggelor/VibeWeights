"""Private continuous training on fixed sensor representations."""
import re
import io
import json
import numpy as np


class Pupil:
    """Two-layer classifier with Adam updates and replay of previously taught examples."""
    def __init__(self, seed, width=96):
        self.rng = np.random.default_rng(seed)
        self.width = width
        self.step = 0

    def learn(self, x, y, steps=12):
        x, y = np.asarray(x, float), np.asarray(y, float)
        if (x.ndim != 2 or y.ndim != 2 or len(x) != len(y) or not len(x)
                or not np.isfinite(x).all() or not np.isfinite(y).all()):
            raise ValueError('invalid supervised sample')
        if not self.step:
            self.params = [self.rng.normal(0, 1/np.sqrt(x.shape[1]), (x.shape[1], self.width)),
                           np.zeros(self.width), self.rng.normal(0, .1, (self.width, y.shape[1])),
                           np.zeros(y.shape[1])]
            self.m = [np.zeros_like(p) for p in self.params]
            self.v = [np.zeros_like(p) for p in self.params]
            self.x, self.y = x.copy(), y.copy()
        else:
            self.x, self.y = np.vstack((self.x, x)), np.vstack((self.y, y))
        for _ in range(steps):
            ids = self.rng.choice(len(self.x), min(64, len(self.x)), replace=False)
            a, b = self.x[ids], self.y[ids]
            h, scores = self.forward(a)
            residual = (scores-b)/len(a)
            hidden = (residual @ self.params[2].T)*(1-h*h)
            gradients = [a.T @ hidden, hidden.sum(0), h.T @ residual, residual.sum(0)]
            self.step += 1
            for p, m, v, g in zip(self.params, self.m, self.v, gradients):
                m *= .9
                m += .1*g
                v *= .999
                v += .001*g*g
                p -= .002*(m/(1-.9**self.step))/(np.sqrt(v/(1-.999**self.step))+1e-8)

    def save(self):
        buf = io.BytesIO()
        np.savez(buf, rng=json.dumps(self.rng.bit_generator.state), step=self.step, width=self.width,
                 x=self.x, y=self.y, **{f'v{i}':p for i,p in enumerate(self.params+self.m+self.v)})
        return buf.getvalue()

    @classmethod
    def load(cls, snapshot):
        with np.load(io.BytesIO(snapshot), allow_pickle=False) as rec:
            head = cls(0, int(rec['width']))
            head.step = int(rec['step'])
            head.rng.bit_generator.state = json.loads(str(rec['rng']))
            head.x, head.y = rec['x'], rec['y']
            params = [rec[f'v{i}'] for i in range(12)]
            head.params, head.m, head.v = params[:4], params[4:8], params[8:]
            return head

    def forward(self, x):
        a,b,c,d = self.params
        h = np.tanh(x @ a+b)
        logits = h @ c+d
        ex = np.exp(logits-logits.max(axis=1, keepdims=True))
        return h, ex/ex.sum(axis=1, keepdims=True)

    def scores(self, x):
        return self.forward(x)[1]


class Methods:
    """Learn a factorised routing decision from linguistic demonstrations."""
    @staticmethod
    def words(phrase):
        return set(re.findall(r'[a-zäöüß]+', phrase.casefold()))

    def matrix(self, examples):
        return np.array([[float(w in self.words(s)) for w in self.vocabulary] for s in examples])

    def fit(self, examples):
        self.exact = dict(examples)
        self.vocabulary = sorted(set.union(*(self.words(s) for s in self.exact)))
        x = self.matrix(list(self.exact))
        self.choices = []
        for field in zip(*self.exact.values()):
            labels = sorted(set(field))
            y = np.eye(len(labels))[[labels.index(v) for v in field]]
            w = x.T @ np.linalg.solve(x @ x.T + .05*np.eye(len(x)), y)
            self.choices.append((labels, w))
        return self

    def choose(self, phrase, available, contradictory=False):
        if contradictory:
            return None
        x = self.matrix([phrase])[0]
        decision = []
        for labels, w in self.choices:
            scores = x @ w
            if len(scores) > 1 and np.diff(np.sort(scores)[-2:])[0] < .15:
                return None
            decision.append(labels[scores.argmax()])
        channel, operation = decision
        if channel not in available or (operation == 'path' and 'plan' not in available):
            return None
        return tuple(decision)


class Query:
    """Learn empirical returns using only calibration episodes, never current replies."""
    def __init__(self, cost=.08):
        self.cost = cost

    def rewards(self, outcomes, truth):
        reward = np.where(outcomes == np.asarray(truth)[:, None], 1., -1.)
        reward[outcomes == -1] = 0.
        reward[:, 1:4] -= self.cost
        return reward

    def fit(self, contexts, outcomes, truth):
        reward = self.rewards(outcomes, truth)
        self.table = {k:reward[[v == k for v in contexts]].mean(0) for k in set(contexts)}
        self.fallback = reward.mean(0)
        return self

    def choose(self, key):
        return int(self.table.get(key, self.fallback).argmax())
