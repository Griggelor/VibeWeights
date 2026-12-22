"""Teacher-side challenge wrappers for the eight sealed PT11AF tasks."""
from random import Random

from course11ad import FORMS, VERBS
from teaching11ad import FAMILIES, phrase, targets
import challenges11ae


def _truth(x, k):
    c, a, b = x[:, 7:].T
    i = k % 4
    p = targets(x, FAMILIES[i])
    # Each four-task set uses the same base family assignment, with fresh
    # curved/product boundaries that are absent from earlier challenge sets.
    if k < 72:
        conditions = (
            (a + .35*c*c > -.15),
            ((a-.2)*(b+.4) + .25*c*c > .05),
            (b + .3*a*c > .15),
            ((a+.25*c)*(b-.2) > .12),
        )
        condition = conditions[i]
    else:
        conditions = (
            ((a > -.35) & (b + .2*c*c > .1)) | ((a < -.8) & (c > .25)),
            ((a*b > .22) ^ (c + .2*a*a < -.15)),
            ((a+b > .25) & (b-c < .65)) | ((a*c < -.3) & (b < -.2)),
            ((a < .1) ^ (b*c > .18)) & (c + .15*b*b < .8),
        )
        condition = conditions[i]
    return p ^ condition


def draw(t, k, n, key, study=False):
    """Preserve earlier tasks; substitute held-out truths for 68 through 75."""
    if 60 <= k <= 67:
        return challenges11ae.draw(t, k, n, key, study)
    if k < 60:
        return t.draw(k, n, key, study)
    if not 68 <= k <= 75:
        raise ValueError(f'not a PT11AF challenge: {k}')
    x, old, _ = t.draw(59, n, key, study)
    return x, old, _truth(x, k)


def text(t, k):
    if k < 60:
        return phrase(t.names[k], 2)
    if 60 <= k <= 67:
        return challenges11ae.text(t, k)
    if not 68 <= k <= 75:
        raise ValueError(f'not a PT11AF challenge: {k}')
    rng = Random(f'af/{t.seed}/words')
    places = ['Canyon', 'Tal', 'Berg', 'Klippe', 'Küste', 'Quelle', 'Mühle', 'Düne']
    rng.shuffle(places)
    verbs = list(VERBS)
    rng.shuffle(verbs)
    j = k - 68
    # Pair tasks four apart so each pair shares its old verb.
    return FORMS[2].format(place=places[j], verb=verbs[j % 4])
