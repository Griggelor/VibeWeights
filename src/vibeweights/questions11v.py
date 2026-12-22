"""A label-blind, delayed-reward strategy for invented contrast questions."""

class Strategy:
    def __init__(self, weights=None, count=0):
        self.weights = list(weights or [0.] * 10)
        self.count = count
        if len(self.weights) != 10:
            raise ValueError('invalid strategy')

    def value(self, features):
        if len(features) != 10:
            raise ValueError('invalid features')
        return sum(a*b for a, b in zip(self.weights, features))

    def choose(self, features):
        if not features:
            raise ValueError('empty pool')
        return max(range(len(features)), key=lambda i: (self.value(features[i]), -i))

    def observe(self, features, reward):
        if len(features) != 10 or not -1 <= reward <= 1:
            raise ValueError('invalid observation')
        error = reward - self.value(features)
        for i, x in enumerate(features):
            self.weights[i] += .05 * error * x
        self.count += 1

    def state(self):
        return {'weights': self.weights[:], 'count': self.count}


def features(field, votes):
    """Seven field indicators, disagreement, unanimous flip, and shared confidence.

    Votes are pairs of binary predictions, one pair per archived expert/child.
    No teacher answer is accepted here.
    """
    if field not in range(7) or not votes:
        raise ValueError('invalid proposal')
    n = len(votes)
    p = [sum(int(v[j]) for v in votes)/n for j in (0, 1)]
    disagreement = sum(4*x*(1-x) for x in p)/2
    unanimous_flip = float(all(v == votes[0] for v in votes) and votes[0][0] != votes[0][1])
    confidence = sum(abs(2*x-1) for x in p)/2
    return [float(field == i) for i in range(7)] + [disagreement, unanimous_flip, confidence]
