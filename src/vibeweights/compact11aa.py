"""Selective release of shared weights using labelled, precommitted guards."""
import numpy as np

from .sharing11w import GROUPS, pack, successes, view


def compact(pool, records):
    """Restore groups until each expert retains its successes on visible guards.

    This rule uses only confirmed training guards. It is conservative for each
    expert, independently of the routing decision, and does not consult exams.
    The cold archive is never modified or referenced by the returned views.
    """
    packed, info = pack(pool, records)
    restored, lost, restored_groups = [], [], {}
    for i, (old, candidate) in enumerate(zip(pool, packed)):
        targets = [successes(old, r) for r in records]
        def losses(model):
            return sum(int((target & ~successes(model, r)).sum())
                       for target, r in zip(targets, records))
        initial = losses(candidate)
        lost.append(initial)
        if not initial:
            continue
        candidate = view(candidate)
        groups = [tuple(k for k in group if k in old.params) for group in GROUPS]
        groups += [(k,) for k in old.params if not any(k in group for group in groups)]
        changed = []
        # Restoration is tentative, and only accepted if it improves visible losses.
        for names in filter(None, groups):
            before = losses(candidate)
            if not before:
                break
            previous = {k: candidate.params[k] for k in names}
            for k in names:
                candidate.params[k] = old.params[k]
            if losses(candidate) < before:
                changed.extend(names)
            else:
                candidate.params.update(previous)
        # Interacting groups may require restoration together.
        if losses(candidate):
            candidate.params = old.params.copy()
            changed = list(old.params)
        for k in changed:
            candidate.params[k] = candidate.params[k].copy()
            candidate.params[k].flags.writeable = False
        packed[i] = candidate
        restored.append(i)
        restored_groups[str(i)] = changed
    arrays = {id(v): v for model in packed for v in model.params.values()}
    for m in packed:
        for original in pool:
            if any(np.shares_memory(a, b) for a in m.params.values() for b in original.params.values()):
                raise ValueError('active weights alias cold archive')
    return packed, dict(proposal=info, restored=restored, restored_tensors=restored_groups,
                        visible_lost=lost, parameter_bytes=sum(v.nbytes for v in arrays.values()),
                        index_bytes=info['index_bytes'])
