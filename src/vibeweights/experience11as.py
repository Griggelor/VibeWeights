"""Private expandable transition heads and an online model of question utility.

Neither the world simulator nor its exam questions live here.
"""
import numpy as np


def softmax(z):
    p = np.exp(z-z.max(axis=-1, keepdims=True))
    return p/p.sum(axis=-1, keepdims=True)


class Head:
    """A categorical network, with a separate trainable row for each edge."""
    def __init__(self, weights=None):
        self.w = np.zeros((8, 4)) if weights is None else np.array(weights, dtype=float, copy=True)
        if self.w.shape != (8, 4) or not np.isfinite(self.w).all():
            raise ValueError('bad transition head')

    def observe(self, row, answer):
        if not (0 <= row < 8 and 0 <= answer < 4):
            raise ValueError('invalid transition')
        # A conflicting observation supersedes the earlier one in this copy.
        # Tied non-target logits permit a scalar softmax gradient update.
        gap = 0.
        for _ in range(96):
            gap += 2.4/(np.exp(gap)+3)
        self.w[row] = gap*(np.eye(4)[answer]-.25)

    def save(self):
        return self.w.tolist()

    def probabilities(self):
        return softmax(self.w)

    def utility(self):
        # Expected gain in answered TWO-step experiments, independent of any exam.
        p = self.probabilities()
        entropy = -(p*np.log(np.maximum(p, 1.e-300))).sum(axis=1)/np.log(4)
        known = (p.max(1) >= .9).reshape(2, 4)
        visits = (p*known.reshape(-1, 1)).sum(0)
        outgoing = known.sum(0)
        return entropy, (np.tile(visits, 2) + p@outgoing)/4.


class Agency:
    """Learn a linear reward model with uncertainty bonuses from actual outcomes."""
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.gram = np.eye(10)
        self.rhs = np.zeros(10)
        self.count = 0

    def choose(self, head, accessible, ages, guest_info, tried):
        entropy, impact = head.utility()
        candidates = []
        for row in range(8):
            uncertain = float(entropy[row])
            fresh = min(float(ages[row])/12, 1.)
            if row % 4 in accessible:
                mode = 'experiment' if uncertain > .5 else 'check'
                z = [1., 0., uncertain, impact[row]*uncertain, fresh, fresh**2,
                     float(mode == 'check'), 0., 0., 0.]
                candidates.append((mode, row, z))
            if guest_info is not None and row not in tried and uncertain > .5:
                complete = float(guest_info[row] == 3)
                candidates.append(('guest', row, [0., 1., 0., 0., 0., 0., 0.,
                                                   complete, impact[row], impact[row]*complete]))
        candidates.append(('abstain', -1, [0.]*10))
        z = np.array([a[2] for a in candidates])
        inv = np.linalg.inv(self.gram)
        means = z@inv@self.rhs
        bonus = .32*np.sqrt(np.maximum(0., ((z@inv)*z).sum(1)))
        # Pay for experiments. Reserve occasional fresh checks even after mastery.
        costs = np.array([{'experiment': .1, 'guest': .14, 'check': .075,
                           'abstain': 0.}[a[0]] for a in candidates])
        score = means + bonus - costs
        j = int(np.argmax(score))
        explore = bool(self.rng.random() < .12)
        if explore:
            j = int(self.rng.integers(len(candidates)-1))
        mode, row, features = candidates[j]
        choice = dict(mode=mode, row=row, mean=round(float(means[j]), 6),
                      bonus=round(float(bonus[j]), 6), explore=explore,
                      uncertainty=round(float(entropy[row]), 6) if row >= 0 else None,
                      gain=round(float(impact[row]), 6) if row >= 0 else None,
                      predicted=int(head.w[row].argmax()) if row >= 0 and entropy[row] < .5 else None)
        return choice, np.array(features)

    def update(self, features, reward):
        self.gram += np.outer(features, features)
        self.rhs += reward*features
        self.count += 1

    def save(self):
        return dict(gram=self.gram.tolist(), rhs=self.rhs.tolist(), count=self.count,
                    rng=self.rng.bit_generator.state)

    @classmethod
    def load(cls, d):
        obj = cls(0)
        obj.gram, obj.rhs = np.array(d['gram']), np.array(d['rhs'])
        obj.count = d['count']
        obj.rng.bit_generator.state = d['rng']
        return obj
