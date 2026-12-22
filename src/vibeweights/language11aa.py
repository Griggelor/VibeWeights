"""A small, revisable association learner; no semantic dictionary is supplied to it."""
import numpy as np


class Student:
    def __init__(self, state=None):
        self.counts = {} if state is None else {k: list(v) for k, v in state.items()}

    @staticmethod
    def key(context, token):
        return str(context) + '|' + str(token)

    def observe(self, context, words, method):
        for word in words:
            key = self.key(context, word)
            row = self.counts.setdefault(key, [0, 0])
            row[method] += 1

    def scores(self, context, words):
        # Unseen context or words never silently acquire a meaning.
        rows = [self.counts.get(self.key(context, word)) for word in words]
        if not rows or any(row is None for row in rows):
            return np.zeros(2)
        return np.sum([np.asarray(row, float) / sum(row) for row in rows], axis=0)

    def choose(self, context, words):
        score = self.scores(context, words)
        if not score.any() or abs(score[0]-score[1]) < .5:
            return None
        return int(np.argmax(score))

    def state(self):
        return {k: list(v) for k, v in sorted(self.counts.items())}


def question(predictions):
    """Select an unanswered input on which the two old methods disagree."""
    p = np.asarray(predictions, bool)
    ids = np.flatnonzero(p[:, 0] != p[:, 1])
    return None if len(ids) == 0 else int(ids[0])


def answer_with_question(student, context, words, predictions, confirmation=None):
    choice = student.choose(context, words)
    q = question(predictions)
    if q is None or confirmation is None:
        return choice, q
    possible = np.flatnonzero(np.asarray(predictions[q], bool) == bool(confirmation))
    # A single binary answer identifies a route only for genuinely distinct forecasts.
    return (int(possible[0]) if len(possible) == 1 else choice), q


class SentenceStudent:
    """Learn route probabilities from binary outcomes, without route labels.

    Words and context-word interactions are sparse trainable parameters. Only
    features observed during instruction are active at inference time.
    """
    def __init__(self, state=None):
        self.weights = {} if state is None else dict(state['weights'])
        self.seen = set() if state is None else set(state['seen'])

    @staticmethod
    def features(context, words):
        features = ['bias'] + ['w:'+w for w in words]
        if context is not None:
            features.append('c:'+context)
            features += ['cw:'+context+':'+w for w in words]
        return features

    def probability(self, context, words):
        f = self.features(context, words)
        z = sum(self.weights.get(k, 0.) for k in f)
        return 1. / (1. + np.exp(-np.clip(z, -30, 30)))

    def choose(self, context, words):
        # Do not silently interpret an entirely unseen content word or context.
        if context is None or 'c:'+context not in self.seen or any('w:'+w not in self.seen for w in words):
            return None
        p = self.probability(context, words)
        return int(p >= .5) if abs(p-.5) >= .12 else None

    def observe(self, context, words, forecasts, answer, rate=.12):
        # Marginal likelihood p(y)=p(route 0)p(y|route 0)+p(route 1)p(y|route 1).
        # Soft forecasts keep updates finite and preserve uncertainty.
        f = self.features(context, words)
        self.seen.update(f)
        p = self.probability(context, words)
        predictions = np.clip(np.asarray(forecasts, float), .02, .98)
        likelihood = predictions if answer else 1.-predictions
        mix = (1-p)*likelihood[0]+p*likelihood[1]
        grad = p*(1-p)*(likelihood[1]-likelihood[0])/mix
        for k in f:
            self.weights[k] = self.weights.get(k, 0.) + rate*float(grad)/len(f)

    def state(self):
        return dict(weights=dict(sorted(self.weights.items())), seen=sorted(self.seen))
