"""Small online fact learners; the host supplies parsing and graph traversal."""
import numpy as np


class Student:
    def __init__(self, state=None):
        if state is None:
            self.pair = np.zeros((3, 8, 8))
            self.entity = np.zeros((8, 8))
            self.relation = np.zeros((3, 8))
            self.cue = np.zeros((2, 8))
            self.local = np.zeros((3, 8, 8))
        else:
            for k in ('pair', 'entity', 'relation', 'cue', 'local'):
                setattr(self, k, np.array(state[k], dtype=float))

    def state(self):
        return {k: getattr(self, k).tolist() for k in ('pair', 'entity', 'relation', 'cue', 'local')}

    def probabilities(self, relation, subject, cue, arm):
        if arm == 'local':
            logits = self.local[relation, subject]
        elif arm == 'shared':
            logits = (self.pair[relation, subject] + self.entity[subject]
                      + self.relation[relation] + (0. if cue is None else self.cue[cue]))
        else:
            raise ValueError('unknown learner')
        exp = np.exp(logits - np.max(logits))
        return exp / exp.sum()

    def predict(self, relation, subject, cue, arm):
        p = self.probabilities(relation, subject, cue, arm)
        return int(np.argmax(p)) if np.max(p) >= .5 else None

    def observe(self, relation, subject, cue, target):
        p = self.probabilities(relation, subject, cue, 'shared')
        grad = -p
        grad[target] += 1
        self.pair[relation, subject] += .35 * grad
        self.entity[subject] += .12 * grad
        self.relation[relation] += .12 * grad
        self.cue[cue] += .12 * grad
        p = self.probabilities(relation, subject, cue, 'local')
        grad = -p
        grad[target] += 1
        self.local[relation, subject] += .5 * grad
