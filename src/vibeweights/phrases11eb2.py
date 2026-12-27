"""Conservative phrase normalization for a second attempt by the frozen EA2 reader."""
from dataclasses import replace

from .attribute11ea import _CONNECTORS
from .triad11du import Frame


def _anchor(intro):
    """Compare the final relational marker independently of an optional article."""
    if intro and intro[-1] in ('a', 'an', 'the'):
        intro = intro[:-1]
    if not intro or intro[-1] not in _CONNECTORS or intro[-1] in ('and', 'or', 'is'):
        return None
    return intro[-1]


def _reference(words, index, pivot, anchor):
    # A repeated noun inside a longer phrase (e.g. "the pilot badge") is
    # insufficient. Require a definite argument next to the predicate.
    if index < pivot and index + 1 != pivot:
        return False
    if index > pivot and index + 1 < len(words) and words[index+1] not in _CONNECTORS:
        return False
    start = max(pivot + 1 if index > pivot else 0, index - 4)
    for k in range(start, index):
        if words[k] != 'the' or index > pivot and k != pivot + 1:
            continue
        span = words[k+1:index]
        if not span:
            return anchor == 'as'
        if span[0] in ('person', 'one'):
            span = span[1:]
        if _anchor(span) == anchor and all(t in _CONNECTORS for t in span):
            return True
    return False


def refine(frame: Frame) -> Frame | None:
    """Shorten only two coordinated introductions. Keep the name and mention order."""
    if frame.blocked:
        return None
    words = frame.tokens
    pivot = words.index('*')
    people = [i for i, t in enumerate(words) if t == '#']
    candidates = []
    for left, right in zip(people, people[1:]):
        if not (left + 3 < right and words[right-1] == 'and'):
            continue
        x = right - 2
        intro = words[left+1:x]
        if any(t in ('*', 'and') for t in intro) or words[x] in _CONNECTORS | {'*'}:
            continue
        anchor = _anchor(intro)
        if anchor is None:
            continue
        for y in range(right + 1, len(words)):
            if words[y] in ('*', '#', 'and'):
                break
            if words[y] in _CONNECTORS or words[x] == words[y]:
                continue
            if y+1 < len(words) and words[y+1] not in ('#', 'the'):
                continue
            other = words[right+1:y]
            if _anchor(other) != anchor or not any(t not in _CONNECTORS for t in intro+other):
                continue
            mentions = [k for k, t in enumerate(words) if t in (words[x], words[y])
                        and k not in (x, y)]
            if (not 1 <= len(mentions) <= 2 or len({words[k] for k in mentions}) != len(mentions)
                    or any(left < k < y or not _reference(words, k, pivot, anchor)
                           for k in mentions)):
                continue
            tokens = (words[:left+1] + ('as',) + words[x:right+1] + ('as',) + words[y:])
            candidates.append(replace(frame, tokens=tokens))
    return candidates[0] if len(candidates) == 1 else None
