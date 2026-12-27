"""Deterministic, label-free selection of further context lessons."""
from vibeweights.world11eh import tokens


def choose(known, offers, budget):
    """Select distinct sentences; reject text outside the EH router contract."""
    if type(budget) is not int or budget < 0:
        raise ValueError('budget must be a nonnegative integer')
    seen = set()
    for sentence in known:
        seen.update(tokens(sentence))
    remaining = {sentence: tokens(sentence) for sentence in offers}
    chosen = []
    while remaining and len(chosen) < budget:
        def rank(sentence):
            unknown = remaining[sentence] - seen
            elsewhere = set().union(*(words for other, words in remaining.items()
                                      if other != sentence))
            recurring = len(unknown & elsewhere)
            return (-recurring, -(len(unknown) - recurring), sentence)
        best = min(remaining, key=rank)
        seen.update(remaining.pop(best))
        chosen.append(best)
    return tuple(chosen)
