"""Sequential return decisions; only observed teacher responses enter calibration."""
import math
import numpy as np
from .switch11ab import vote


def initial():
    return {'agree': 3, 'disagree': 1, 'episodes': 0}


def update(state, journal, predictions, prior):
    state = dict(state)
    votes = [vote(predictions[i], y, prior) for i, y in journal]
    votes = [v for v in votes if v is not None]
    if len(votes) >= 2 and votes.count(0) != votes.count(1):
        consensus = int(votes.count(1) > votes.count(0))
        state['agree'] += votes.count(consensus)
        state['disagree'] += votes.count(1-consensus)
    state['episodes'] += 1
    return state


def plan(prior, predictions, answers, state, policy='learned', corruption=None,
         random_seed=0, omit=None, checkpoint=None):
    """Ask without replacement; corruption is a teacher-side position only.

    omit is an index in the candidate pool, removing the response and question.
    A checkpoint contains observed journal only; all future choices are replanned.
    """
    p = np.asarray(predictions, float); y = np.asarray(answers, int)
    if p.ndim != 2 or p.shape != (len(y), 2) or prior not in (0, 1):
        raise ValueError('invalid inputs')
    limits = {'learned': 12, 'fixed4': 4, 'fixed12': 12, 'random4': 4, 'random12': 12}
    if policy not in limits:
        raise ValueError('unknown policy')
    journal = [] if checkpoint is None else [list(x) for x in checkpoint]
    excluded = set([] if omit is None else [int(omit)])
    if any(i in excluded for i, _ in journal) or len({i for i, _ in journal}) != len(journal):
        raise ValueError('invalid checkpoint')
    # Fixed pseudocounts regularize the learned reliability, with conservative caps.
    reliability = min(.90, max(.55, state['agree'] / (state['agree'] + state['disagree'])))
    threshold = math.log(9) / math.log(reliability / (1 - reliability))
    ranking = np.random.default_rng(random_seed).permutation(len(p)).tolist() if policy.startswith('random') else np.argsort(-np.abs(p[:, 1]-p[:, 0]), kind='stable').tolist()
    choice = None
    votes = [vote(p[i], a, prior) for i, a in journal]
    while True:
        v0, v1 = votes.count(0), votes.count(1)
        margin = abs(v1-v0)
        if policy == 'learned' and len(journal) >= 2 and margin >= threshold:
            choice = int(v1 > v0); break
        if len(journal) >= limits[policy] or len(journal)+len(excluded) >= len(p):
            if policy != 'learned' and v0 != v1:
                choice = int(v1 > v0)
            break
        used = {i for i, _ in journal} | excluded
        idx = next(i for i in ranking if i not in used)
        answer = int(y[idx]) ^ int(corruption == len(journal))
        journal.append([int(idx), answer])
        votes.append(vote(p[idx], answer, prior))
    return {'journal': journal, 'choice': choice, 'state': update(state, journal, p, prior)}
