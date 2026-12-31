"""Cross the way sources are judged with direct local participation."""
from math import sumprod
from .orient11ja import Snapshot, WIDTH
from .specialists11gh import UNIT, vector, rounded

RULES = ('learn', 'mean', 'flip', 'empirical', 'masked')
ARMS = tuple(suffix for rule in RULES for suffix in (rule, rule + '_plus')) + ('local',)
# JA's cosine to the receiver, absolute value, signed square and interaction.
OWN_COLUMNS = frozenset((2, 7, 11, 14))


def credits(design, beta, *, masked=False):
    vector(beta, WIDTH)
    if type(masked) is not bool:
        raise ValueError('invalid mask')
    active = tuple(0 if masked and i in OWN_COLUMNS else v for i, v in enumerate(beta))
    return tuple(max(-1000, min(1000, rounded(sumprod(vector(row, WIDTH), active), UNIT)))
                 for row in design)


def comparison(view, beta):
    if type(view) is not Snapshot:
        raise ValueError('expected a validated snapshot')
    rows = view.design()
    fit = credits(rows, beta)
    rules = (fit, (1000,) * len(rows), tuple(-1000 if r[1] < 0 else 1000 for r in rows),
             tuple(10*r[1] for r in rows), credits(rows, beta, masked=True))
    local = view.combine((0,) * len(rows))
    # Cancellation with available donors is different from an empty source set.
    if not rows:
        return (local,) * len(ARMS)
    return tuple(view.combine(c, add) for c in rules for add in (False, True)) + (local,)
