"""Retention after unrelated instruction, with zero further target answers."""
import json
from random import Random

from course11ad import require, encode, digest
from challenges11ae import draw, text
from train11ad import lesson_step
from vibeweights.block11ae import INDEX, Reader, extend, apply


def intervene(t, state):
    """Continue in the next complete six-lesson windows on familiar tasks only."""
    tasks = list(range(12))*2
    Random(f'ae/{t.seed}/pause').shuffle(tasks)
    copy = dict(state=dict(state, paths=list(state['paths'])), origins=[], history=[])
    for j, k in enumerate(tasks, INDEX+1-48):
        lesson_step(t, copy, j, k)
    require(sum(bool(v[5]) for v in copy['history']) == 4, 'pause budget drift')
    return copy


def withdraw(t, before, saved, clean):
    """Remove the whole target episode and replay the subsequent 24 lessons."""
    body, seal = saved
    require(digest(body) == seal, 'bad undo point')
    state = json.loads(body)
    require(state == before and intervene(t, state) == clean, 'withdrawal drift')


def recall(t, k, state, sample):
    x, old, y = sample
    p = extend(x, old, state['paths'])
    i = int(Reader(state['reader']).risk(text(t, k), p.shape[1]).round(12).argmin())
    return [i, int(((p[:, i] >= .5) == y).sum())]


def delayed(t, k, before, after, e, clean=None):
    """Measure forced replay separately from normal unaided language access."""
    body = encode(after)
    restarted = json.loads(body)
    require(restarted == after, 'restart drift')
    later = intervene(t, restarted)
    if clean is not None:
        require(later == intervene(t, after), 'resumed trajectory drift')
        prior, reference = clean
        withdraw(t, before, prior, reference)
    end = later['state']
    require(end['paths'][:len(after['paths'])] == after['paths'], 'old path changed')
    sample = draw(t, k, 128, f'pause/{k}/test')
    x, old, y = sample
    p = extend(x, old, end['paths'])
    # Some provisional compositions were never admitted. Replay those externally.
    if len(after['paths']) > len(before['paths']):
        out = p[:, old.shape[1]+len(before['paths'])]
    elif e['link'] is None:
        out = p[:, e['pick']]
    else:
        out = apply(e['link'], x, p)
    return dict(direct=int(((out >= .5) == y).sum()), admitted=len(after['paths']) > len(before['paths']),
                immediate=recall(t, k, after, sample), later=recall(t, k, end, sample),
                history=digest(later['history']), replay_checked=clean is not None)
