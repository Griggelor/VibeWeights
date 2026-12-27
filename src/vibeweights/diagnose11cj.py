"""Shadow diagnoses over a recipient's own switch beliefs, without evaluation labels."""
from dataclasses import dataclass

import numpy as np

from . import core11cg as cg


def counterfactuals(recipient, source, vehicles, routes):
    """Row zero is unchanged. Each following row changes exactly one recalled switch."""
    facts, core = cg.load(recipient, source)
    positions, switches = cg.recall(facts)
    vehicles, routes = np.asarray(vehicles), np.asarray(routes)
    # Use the same ID/shape validation as ordinary inference before any array lookup.
    baseline = cg.predict(recipient, source, vehicles, routes)[:, -1]
    bank = np.tile(switches, (33, 1))
    bank[np.arange(1, 33), np.arange(32)] ^= 1
    state = np.tile(positions[vehicles], (33, 1))
    for ids in routes.T:
        move = bank[:, ids]
        state = cg.transition(core, state.ravel(), move.ravel()).reshape(state.shape)
    if not np.array_equal(baseline, state[0]):
        raise AssertionError('counterfactual baseline disagrees with recipient')
    return state


@dataclass(frozen=True)
class Diagnosis:
    survivor: int | None
    status: str
    probes: tuple
    remaining: tuple


def diagnose(bank, observe, head, *, limit=8, random=None):
    """For each hypothesis H and experiment e, H implies its simulated outcome.

    observe(index) is the only feedback. An explicitly absent head (None) selects
    the direct comparison control. An empty Head supplies NO inference ability.
    """
    if (bank.ndim != 2 or not bank.size or bank.dtype.kind not in 'iu' or
            bank.min() < 0 or bank.max() > 3 or type(limit) is not int or limit < 1):
        raise ValueError('bad experiment bank or budget')
    remaining = np.arange(len(bank))
    available = np.ones(bank.shape[1], dtype=bool)
    history = []
    for _ in range(min(limit, bank.shape[1])):
        if len(remaining) <= 1:
            break
        ids = np.flatnonzero(available)
        if random is None:
            # Expected remaining hypotheses under a uniform prior, times current count.
            predictions = bank[remaining]
            cost = sum(((predictions == v).sum(axis=0))**2 for v in range(4))
            index = int(ids[cost[ids].argmin()])
        else:
            index = int(random.choice(ids))
        available[index] = False
        answer = observe(index)
        if type(answer) is not int or not 0 <= answer < 4:
            raise ValueError('invalid observation')
        agreements = bank[remaining, index] == answer
        if head is None:
            keep = agreements
        else:
            reject = head.step(True, False) == -1
            reject_match = head.step(True, True) == -1
            # This client only consumes exclusions. Positive votes cannot authorize edits.
            keep = np.where(agreements, not reject_match, not reject)
        remaining = remaining[keep]
        history.append((index, answer, len(remaining)))
    survivor = int(remaining[0]) if len(remaining) == 1 else None
    status = 'unique' if survivor is not None else 'ambiguous' if len(remaining) else 'inconsistent'
    return Diagnosis(survivor, status, tuple(history), tuple(map(int, remaining)))


def shadow(recipient, source, kernel, kernel_hash, candidate):
    """Rebuild on a copy by CF's one-hot row transfer. Confirm effects before returning."""
    if type(candidate) is not int or not 0 <= candidate <= 32:
        raise ValueError('expected zero or a single switch')
    base, original = cg.load(recipient, source)
    positions, switches = cg.recall(base)
    wanted = switches.copy()
    new = [a.copy() for a in base]
    if candidate:
        slot = candidate - 1
        wanted[slot] ^= 1
        peers = np.flatnonzero(switches == wanted[slot])
        if not len(peers):
            raise ValueError('missing reference')
        new[0][32+slot] = base[0][32+peers[0]]
    blob = cg.assimilate(new, kernel, source, kernel_hash)
    restored, core = cg.load(blob, source)
    p, s = cg.recall(restored)
    if (not np.array_equal(p, positions) or not np.array_equal(s, wanted) or
            cg.weights(core, cg.CORE) != cg.weights(original, cg.CORE)):
        raise ValueError('unintended effect')
    return blob
