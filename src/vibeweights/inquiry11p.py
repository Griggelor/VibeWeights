"""Deterministic, answer-free candidate invention and matched-budget selection.

Voters are prediction functions, not answer sources. No labels are requested or
used. An episode is (initial readings, steps, goal), as in routes11o.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import random


def _episode(ep, min_steps, max_steps):
    """Validate and copy an episode in a canonical name order."""
    try:
        state, steps, goal = ep
        if not isinstance(state, dict) or len(state) != 3:
            raise ValueError('initial state must have three registers')
        names = sorted(state)
        if any(not isinstance(n, str) or not n for n in names):
            raise ValueError('register names must be nonempty strings')
        if any(type(state[n]) is not int or not 10 <= state[n] <= 22 for n in names):
            raise ValueError('initial readings must be integers from 10 to 22')
        if not isinstance(steps, (list, tuple)) or not min_steps <= len(steps) <= max_steps:
            raise ValueError('invalid number of steps')
        copied = []
        for step in steps:
            a, b, threshold, sign, size = step
            if (a not in state or b not in state or a == b or
                type(threshold) is not int or not 0 <= threshold <= 45 or
                type(sign) is not int or sign not in (-1, 1) or
                type(size) is not int or not 1 <= size <= 5):
                raise ValueError('invalid step')
            copied.append((a, b, threshold, sign, size))
        if type(goal) is not int or not 0 <= goal <= 45:
            raise ValueError('invalid goal')
        return ({n: state[n] for n in names}, copied, goal)
    except (TypeError, KeyError, ValueError) as exc:
        raise ValueError('invalid episode') from exc


def _near(rng, value):
    return max(0, min(45, value + rng.randint(-5, 5)))


def _step(rng, state):
    a, b = rng.sample(sorted(state), 2)
    return (a, b, _near(rng, state[a]), rng.choice((-1, 1)), rng.randint(1, 5))


def _fresh(rng, min_steps, max_steps):
    state = {n: rng.randint(10, 22) for n in ('A', 'B', 'C')}
    steps = [_step(rng, state) for _ in range(rng.randint(min_steps, max_steps))]
    return state, steps, _near(rng, state[steps[-1][1]])


def _variant(rng, examples, min_steps, max_steps):
    state, steps, goal = deepcopy(rng.choice(examples))
    names = sorted(state)
    # Recombination translates register identities by sorted position, rather
    # than relying on the insertion order of either input dictionary.
    if len(examples) > 1 and rng.randrange(2):
        other_state, other_steps, other_goal = rng.choice(examples)
        mapping = dict(zip(sorted(other_state), names))
        suffix = [(mapping[a], mapping[b], t, s, z) for a, b, t, s, z in other_steps]
        steps = (steps[:rng.randint(0, len(steps))] + suffix[rng.randrange(len(suffix)):])[:max_steps]
        goal = other_goal
    action = rng.randrange(8)
    if action == 0:
        state[rng.choice(names)] = rng.randint(10, 22)
    elif action == 1:
        goal = _near(rng, state[steps[-1][1]]) if steps else rng.randint(0, 45)
    elif action == 2 and len(steps) < max_steps:
        steps.insert(rng.randrange(len(steps) + 1), _step(rng, state))
    elif action == 3 and len(steps) > min_steps:
        steps.pop(rng.randrange(len(steps)))
    elif action == 6 and len(steps) < max_steps:
        # Repeat an event at another point in this invented history.
        steps.insert(rng.randrange(len(steps)+1), rng.choice(steps))
    elif action == 7:
        # Try a previously written name as an operand of the final event.
        a, b, t, sign, size = steps[-1]
        name = rng.choice(steps)[1]
        steps[-1] = (name if name != b else a, b, _near(rng, state[name]), sign, size)
    elif steps:
        i = rng.randrange(len(steps))
        a, b, threshold, sign, size = steps[i]
        kind = rng.randrange(5)
        if kind == 0:
            a, b = rng.sample(names, 2)
        elif kind == 1:
            threshold = _near(rng, state[a])
        elif kind == 2:
            sign = -sign
        elif kind == 3:
            size = rng.randint(1, 5)
        else:
            a, b = b, a
        steps[i] = (a, b, threshold, sign, size)
    while len(steps) < min_steps:
        steps.append(_step(rng, state))
    return state, steps, goal


def propose(seed, examples, voters, width=16, mode='invent', offers=None, *,
            min_steps=1, max_steps=6):
    """Return (episode, statistics) with exactly width * len(voters) predictions.

    ``invent`` generates a mixture of fresh and recombined examples; ``offered``
    scores the first ``width`` fresh offers; ``random`` scores the same offers
    but chooses uniformly; ``repeat`` samples known examples with replacement.
    Fresh means absent from examples and unique within the inspected offers.
    Step limits are experiment parameters.
    Counts distinguish locally generated candidates from supplied candidates;
    none of the modes silently rejects or retries candidates.
    """
    if type(width) is not int or width < 1:
        raise ValueError('width must be a positive integer')
    if (type(min_steps) is not int or type(max_steps) is not int or
            not 1 <= min_steps <= max_steps):
        raise ValueError('step limits must satisfy 1 <= min <= max')
    if mode not in ('invent', 'offered', 'random', 'repeat'):
        raise ValueError('unknown mode')
    voters = list(voters)
    if not voters or any(not callable(v) for v in voters):
        raise ValueError('at least one callable voter is required')
    examples = [_episode(ep, min_steps, max_steps) for ep in examples]
    rng = random.Random(seed)
    generated = 0
    if mode == 'invent':
        candidates = []
        generated = width
    elif mode in ('offered', 'random'):
        if offers is None or len(offers) < width:
            raise ValueError('at least width offers are required')
        candidates = [_episode(ep, min_steps, max_steps) for ep in offers[:width]]
        known = {_key(ep) for ep in examples}
        keys = [_key(ep) for ep in candidates]
        if len(set(keys)) != width or any(k in known for k in keys):
            raise ValueError('offers must be fresh and distinct')
    else:
        if not examples:
            raise ValueError('repeat requires examples')
        candidates = [deepcopy(rng.choice(examples)) for _ in range(width)]

    trace = []
    scores = []
    for i in range(width):
        if mode == 'invent':
            # Later variations can descend from the best candidate inspected
            # so far; generating it needs no additional voter calls.
            parents = examples
            if candidates:
                winner = candidates[max(range(i), key=lambda k: (scores[k], k))]
                parents = [winner, rng.choice(candidates), rng.choice(examples or candidates)]
            ep = (_fresh(rng, min_steps, max_steps) if not parents or i % 2 == 0
                  else _variant(rng, parents, min_steps, max_steps))
            candidates.append(ep)
        else:
            ep = candidates[i]
        predictions = []
        for voter in voters:
            prediction = voter(deepcopy(ep))
            if not isinstance(prediction, (tuple, list)) or len(prediction) != 2:
                raise ValueError('voters must return a pair')
            predictions.append(tuple(prediction))
        try:
            counts = Counter(predictions)
            score = len(voters) ** 2 - sum(n * n for n in counts.values())
            trace.append([ep, predictions, score])
            _key(trace[-1])
        except (TypeError, ValueError) as exc:
            raise ValueError('predictions must be hashable and JSON serializable') from exc
        scores.append(score)
    selected = rng.randrange(width) if mode in ('random', 'repeat') else max(range(width), key=scores.__getitem__)
    digest = hashlib.sha256(_key([mode, trace, selected]).encode('utf-8')).hexdigest()
    return deepcopy(candidates[selected]), dict(predictions=width * len(voters), inspected=width,
                                                 generated=generated, discarded=0,
                                                 disagreement=scores[selected], digest=digest)


def _key(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
