"""Filter a reciprocal LG proposal using only the initial local teaching block."""
import numpy as np

from . import prior11lg as lg
from . import partial11ju as ju


def supported(block, bank, pairs):
    """Keep proposals with at least half coverage and a strict majority of votes.

    No alignment labels are required. An ambiguous vote helps neither class.
    Validity and reciprocity of the supplied pairs are checked against the
    issuing block, so a reordered or stale bank cannot silently change them.
    """
    lg.le._examples(block,6)
    local = ju.unit(ju.ridge(block))
    if type(bank) is not np.ndarray or bank.shape!=local.shape:
        raise ValueError('incompatible bank')
    if not bank.any(axis=1).all():
        raise ValueError('empty bank row')
    expected = ju.links(local,bank,0)['mutual']
    if (type(pairs) is not np.ndarray or pairs.dtype.kind!='i'
            or not np.array_equal(expected,pairs)):
        raise ValueError('stale or invalid assignment')
    if block.shape[2]*1024*32768>=2**63:
        raise ArithmeticError('vote overflow')
    scores = block.astype(np.int64) @ bank.astype(np.int64).T
    top = scores==scores.max(axis=2,keepdims=True)
    votes = (top & (top.sum(axis=2,keepdims=True)==1)).sum(axis=1)
    result = pairs.copy()
    for i,j in enumerate(pairs):
        if j>=0 and (2*votes[i,j]<block.shape[1] or 2*votes[i,j]<=votes[:,j].sum()):
            result[i] = -1
    return result
