"""Online competition between shared and pair-specific predictions from outcomes."""
import numpy as np


class Student:
    def __init__(self, seed, state=None):
        if state is None:
            rng = np.random.default_rng(seed)
            self.u = rng.normal(0, .35, 6)
            self.v = rng.normal(0, .35, 6)
            self.local = np.zeros((6, 6))
            self.mass = np.zeros((6, 6))
            self.loss = np.zeros((6, 6, 2))
        else:
            self.u, self.v, self.local, self.mass, self.loss = [np.array(state[k], float) for k in ('u', 'v', 'local', 'mass', 'loss')]

    def state(self):
        return {k: getattr(self, k).tolist() for k in ('u', 'v', 'local', 'mass', 'loss')}

    def probabilities(self, c, v):
        shared = 1 / (1 + np.exp(-np.clip(self.u[c] * self.v[v], -15, 15)))
        local = 1 / (1 + np.exp(-self.local[c, v]))
        # Prior favors transfer; feedback can shift weight toward a local memory.
        z = np.clip(self.loss[c, v, 1] - self.loss[c, v, 0] + 1., -15, 15)
        weight = 1 / (1 + np.exp(-z))
        return float(shared), float(local), float(weight * shared + (1-weight) * local)

    def observe(self, c, v, predictions, outcome):
        """Only the two candidate outcomes and observed outcome are available."""
        p = self.probabilities(c, v)
        likelihood = np.where(np.asarray(predictions) == outcome, .98, .02)
        for k in range(2):
            prob = (1-p[k])*likelihood[0]+p[k]*likelihood[1]
            self.loss[c, v, k] = .94*self.loss[c, v, k] - np.log(prob)
        # Soft posterior trains both representations, with no supplied method identity.
        denom = (1-p[0])*likelihood[0]+p[0]*likelihood[1]
        posterior = p[0]*likelihood[1]/denom
        grad = posterior-p[0]
        old_u, old_v = self.u[c], self.v[v]
        self.u[c] += .35 * (grad*old_v - .001*old_u)
        self.v[v] += .35 * (grad*old_u - .001*old_v)
        denom = (1-p[1])*likelihood[0]+p[1]*likelihood[1]
        posterior = p[1]*likelihood[1]/denom
        self.local[c, v] = np.clip(self.local[c, v]+.5*(posterior-p[1]), -5, 5)
        self.mass[c, v] += 1
