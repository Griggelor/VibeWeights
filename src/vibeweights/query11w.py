"""Teacher-blind selection among paired predictions of competing explanations."""
from collections import Counter


def split_score(votes):
    """Probability two explanations disagree on the joint endpoint prediction."""
    if not votes:
        raise ValueError('no explanations')
    counts = Counter(tuple(map(int, pair)) for pair in votes)
    n = len(votes)
    return 1.0 - sum((count / n) ** 2 for count in counts.values())


def disagreement(votes):
    if not votes:
        raise ValueError('no explanations')
    n = len(votes)
    p = [sum(int(v[j]) for v in votes) / n for j in (0, 1)]
    return sum(2 * x * (1 - x) for x in p)


def choose(mode, predictions, fields, round_number, random_index):
    if not predictions or len(predictions) != len(fields):
        raise ValueError('invalid candidates')
    if mode == 'random':
        return random_index % len(fields)
    if mode == 'fixed':
        target = round_number % 7
        return next((i for i, f in enumerate(fields) if f == target), 0)
    if mode not in ('split', 'disagree'):
        raise ValueError('unknown policy')
    metric = split_score if mode == 'split' else disagreement
    return max(range(len(fields)), key=lambda i: (metric(predictions[i]), -i))
