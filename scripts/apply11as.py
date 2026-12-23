"""Deployment-only path. No link to guest scores, teacher tables or exam targets."""
import json
import numpy as np
from vibeweights.experience11as import Head
from vibeweights.method11as import Method


class Application:
    def __init__(self, state):
        if set(state) != {'methods', 'heads'}:
            raise ValueError('only network parameters may enter this path')
        self.methods = [Method.load(json.dumps(d)) for d in state['methods']]
        self.heads = [Head(weights).probabilities().reshape(2, 4, 4) for weights in state['heads']]

    def scores(self, cues):
        result = []
        for method, world, x in cues:
            ops = np.concatenate([self.heads[world], self.heads[(world+1) % len(self.heads)][:1]])
            p = self.methods[method].distribution(ops, x)
            result.append(int(p.argmax()) if p.max() >= .9 else None)
        return result


if __name__ == '__main__':
    import sys
    state, cues = json.load(sys.stdin)
    json.dump(Application(state).scores(cues), sys.stdout)
