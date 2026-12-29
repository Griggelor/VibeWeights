"""Estimate the return of a selective intervention before looking at vectors."""
from math import isfinite


def choose(features, history):
    """Five nearest earlier paired trials. Ties go to the earlier observation."""
    def valid(row):
        return (type(row) is list and len(row) == 4 and
                all(type(x) in (float, int) and isfinite(x) and 0 <= x <= 1 for x in row))

    if not valid(features) or len(history) < 5:
        raise ValueError('incomplete forecast')
    distances = []
    for i, (other, gain) in enumerate(history):
        if not valid(other) or type(gain) is not int or abs(gain) > 36:
            raise ValueError('invalid history')
        distances.append((sum(abs(a-b) for a,b in zip(features, other, strict=True)), i))
    nearest = [i for _, i in sorted(distances)[:5]]
    estimate = sum(history[i][1] for i in nearest)/5
    return dict(nearest=nearest, estimate=estimate,
                action='subset' if features[1] and estimate > 0 else 'none')


def qualifies(rows):
    if len(rows) != 24:
        raise ValueError('expected 24 new groups')

    def safe(arm):
        return not any(arm[k] for k in ('wrong', 'false', 'old_missed'))

    def delta(row, a, b='none'):
        return row[a]['right'] - row[b]['right']

    return ({row['decision']['action'] for row in rows} == {'none','subset'}
            and all(safe(row['chosen']) for row in rows)
            and sum(safe(r['subset']) and delta(r,'subset') > 0 for r in rows) >= 4
            and sum(delta(r,'chosen') > 0 for r in rows) > sum(delta(r,'chosen') < 0 for r in rows)
            and all(sum(delta(r,'chosen',a) for r in rows) > 0
                    for a in ('none','permuted','subset')))
