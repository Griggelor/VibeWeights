"""Experimental causal question selection and lexical reading on the BO graph."""
from collections import Counter
import re
import unicodedata

if __package__:
    from .strategy11bo import allocate
else:
    from strategy11bo import allocate


def select(adviser, history, seen, bought, *, frequency=False, cap=False):
    """One offer after the first 32 reads. No access to targets or future requests."""
    counts = Counter(seen)
    if sum(counts.values()) != 32 or not counts.keys() <= adviser.local.keys():
        raise ValueError('expected 32 local requests')
    if not frequency and not history.pairs:
        return ()
    values = {}
    for key in adviser.planner.effects:
        if key in bought:
            continue
        peers = adviser.b.links[key]
        hits = sum(counts[p] for p in peers)
        if not hits:
            continue
        if frequency:
            values[key] = (hits,)
        else:
            # Extrapolate the last 32 reads over the next 64. Optimistic about
            # correct teachers, pessimistic about the veto catching bad reports.
            gain = 2 * sum(counts[p] * adviser.local[p][1] for p in peers)
            if cap:
                # The inherited BO gain is for one visit per peer.
                effect, _ = adviser.planner.effects[key]
                gain = min(gain, effect * 2 * hits / len(peers))
            values[key] = history.values(gain, 10 * hits)
    return allocate(values, 2)


def words(adviser, book, language, text):
    """Read candidate glosses from unsegmented input. No sentence generation."""
    if language not in ('fr', 'it') or type(text) is not str:
        raise ValueError('expected French or Italian text')
    tokens = re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', text).casefold())
    return [(word, adviser.read(book, language + word)) for word in tokens]
