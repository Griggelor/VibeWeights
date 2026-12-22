"""Localize a first disagreement using separately measured intermediate values.

The learner sees only numerical observations and candidate predictions, not the
source identity, fault construction, or the assessor's expected diagnosis.
"""


def learn(records):
    """Return a replayable private intervention for each available source.

    Each stage record contains observed source values, verified measurements,
    and candidate predictions on the same inputs. Ties follow candidate order.
    No intervention is made if every measured intermediate agrees.
    """
    result = {}
    for source, stages in sorted(records.items()):
        first = None
        for stage, record in enumerate(stages):
            if record['observed'] != record['reference']:
                first = stage
                break
        if first is None:
            result[source] = None
            continue
        record = stages[first]
        scores = [sum(a != b for a, b in zip(pred, record['reference']))
                  for pred in record['candidates']]
        best = min(range(len(scores)), key=lambda i: (scores[i], i))
        result[source] = {'stage': first, 'candidate': best, 'errors': scores[best]}
    return result


def naive(records):
    """Final-output-only control: spend the same measurements on final values."""
    result = {}
    for source, record in sorted(records.items()):
        if record['observed'] == record['reference']:
            result[source] = None
            continue
        scores = [sum(a != b for a, b in zip(pred, record['reference']))
                  for pred in record['candidates']]
        best = min(range(len(scores)), key=lambda i: (scores[i], i))
        result[source] = {'stage': 2, 'candidate': best, 'errors': scores[best]}
    return result
