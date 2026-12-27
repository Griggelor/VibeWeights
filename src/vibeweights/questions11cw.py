"""Budgeted lexical review from the detached model's own decision margins."""
from .lexical11ct import _word


def questions(model, candidates, per_topic):
    """Choose near-boundary examples without pole labels or downstream outcomes."""
    if type(per_topic) is not int or per_topic < 0:
        raise ValueError('invalid review budget')
    groups = {}
    for topic, word in candidates:
        index = model.names.index(topic)
        margins = groups.setdefault(topic, {})
        if _word(word) in margins:
            raise ValueError('duplicate candidate')
        margins[word] = abs(float(model.scores(word)[index]))
    return tuple((topic, word) for topic, margins in sorted(groups.items())
                 for word in sorted(margins, key=lambda w: (margins[w], w))[:per_topic])
