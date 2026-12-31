"""Check proposed weight links using two disjoint sets of local lessons."""
import numpy as np


def confirm(samples, received, proposed):
    """Filter a partial one-to-one assignment, without filling rejected slots.

    Rows of the score matrix represent local classes, columns are donor slots.
    A donor must respond most strongly to the proposed local class. The mutual
    control also requires the local class to prefer that donor slot.
    """
    if any(type(x) is not np.ndarray or x.dtype.kind != 'i'
           for x in (samples, received, proposed)) or samples.ndim != 3:
        raise ValueError('integer samples, directions and assignments required')
    n, examples, width = samples.shape
    if (n < 2 or not width or not examples or examples % 2
            or received.shape != (n, width) or proposed.shape != (n,)
            or int(samples.min()) < 0 or int(samples.max()) > 1024
            or int(received.min()) < -32768 or int(received.max()) > 32768
            or int(proposed.min()) < -1 or int(proposed.max()) >= n):
        raise ValueError('invalid local lessons or proposal')
    # Bound every partial sum, including the sum of both halves, before BLAS.
    if width * examples * 1024 * 32768 >= 2**53:
        raise ValueError('inexact comparison')
    present = proposed >= 0
    slots = proposed[present].astype(np.int64)
    if len(np.unique(slots)) != len(slots) or not received[slots].any(axis=1).all():
        raise ValueError('reused or absent donor')
    local = np.flatnonzero(present)
    directions = received.astype(np.float64).T
    left, right = (part.sum(axis=1, dtype=np.int64).astype(np.float64) @ directions
                   for part in np.split(samples, 2, axis=1))

    def wins(scores, rows, columns):
        best = scores.max(axis=0)
        unique = (scores == best).sum(axis=0) == 1
        return (unique[columns] & (best[columns] > 0)
                & (scores[rows, columns] == best[columns]))

    def restrict(keep):
        output = np.full(n, -1, dtype=np.int64)
        output[local[keep]] = slots[keep]
        return output

    split = wins(left, local, slots) & wins(right, local, slots)
    mutual = split & wins(left.T, slots, local) & wins(right.T, slots, local)
    return dict(joint=restrict(wins(left + right, local, slots)),
                split=restrict(split), mutual=restrict(mutual))
