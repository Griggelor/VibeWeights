"""Teacher-side challenge wrappers for the eight sealed PT11AE tasks."""
from random import Random
from course11ad import FORMS, VERBS
from teaching11ad import FAMILIES, phrase, targets


def _truth(x, k):
    c, a, b = x[:, 7:].T
    i = k % 4
    p = targets(x, FAMILIES[i])
    if k == 60:
        condition = a*a + c*c < 1.45
    elif k == 61:
        condition = (a+b)*(a-b)*(c-.1) > 0
    elif k == 62:
        condition = b*b + c*c < .92
    elif k == 63:
        condition = (a-.4)*(b+.2)*c < 0
    elif k == 64:
        condition = ((a > 0) & (b > 0)) | ((a < -.5) & (c < 0))
    elif k == 65:
        condition = ((a > -.2) ^ (b*c > 0)) & (c < 1.1)
    elif k == 66:
        condition = (a+b > 0) | ((b-c > 0) & (a*c < 0))
    elif k == 67:
        condition = ((a < 0) & (b < 0)) ^ (c > 0)
    else:
        raise ValueError(f'not a PT11AE challenge: {k}')
    return p ^ condition


def draw(t, k, n, key, study=False):
    """Use legacy truth unchanged through 59, then substitute sealed truth."""
    if k < 60:
        return t.draw(k, n, key, study)
    x, old, _ = t.draw(59, n, key, study)
    return x, old, _truth(x, k)


def text(t, k):
    if k < 60:
        return phrase(t.names[k], 2)
    rng = Random(f'ae/{t.seed}/words')
    places = ['See', 'Wald', 'Insel', 'Turm', 'Park', 'Bahnhof', 'Hügel', 'Tor']
    rng.shuffle(places)
    verbs = list(VERBS)
    rng.shuffle(verbs)
    return FORMS[2].format(place=places[k-60], verb=verbs[(k-60) % len(verbs)])
