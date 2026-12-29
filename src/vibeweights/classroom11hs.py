"""Bind the immutable HB main-path decision, including the service behind its price."""
from .assess11fa import encode, pin
from .ledger11gx import stamp
from .lessons11ho import validate

HB_PIN = '999b846da6bb84fdd132c962fe3418a032e56f0ba15d0fac4e90752d2a4e2f20'


def _item(desk):
    seed, _, _, _, _, vote, outcomes, arms = desk
    choice = arms[0]
    kind, index, fee, slot, actions, score, _, _ = choice
    if (type(seed) is not int or any(type(n) is not int for n in choice)
            or not 0 <= kind <= 4 or fee != (0, 1, 2, 1, 2)[kind]
            or (index != -1 if not kind else index not in range(4))
            or (kind > 2 and vote is None)
            or slot not in ((index, -1) if kind == 4 else (index,) if kind == 3 else (-1,))
            or not 0 <= actions < 256 or len(outcomes) != 2 or any(len(r) != 8 for r in outcomes)
            or sum(int(outcomes[actions >> j & 1][j]) for j in range(8)) != score):
        raise ValueError('inconsistent HB service')
    return fee, score, stamp([seed, choice[:5]])


def bind(report, receipts, *, development=False):
    if (type(report) is not dict or report.get('schema') != 'vw-classroom-1'
            or type(development) is not bool or report.get('development') is not development
            or type(report.get('rows')) is not list or not report['rows']
            or len(report['rows'])%12 or not report.get('arms') or report['arms'][0] != 'joint'):
        raise ValueError('unrecognized source or incomplete classroom')
    groups = len(report['rows'])//12
    if (development and groups > 4
            or not development and (groups != 24 or pin(encode(report)+b'\n') != HB_PIN)):
        raise ValueError('incomplete HB test')
    issued = []
    remaining = 0
    for i, (split, group, period, cap, desks) in enumerate(report['rows']):
        half, k = divmod(i, 6*groups)
        if (split != ('exam', 'transfer')[half] or type(group) is not int or group != k//6
                or type(period) is not int or period != k%6
                or type(cap) is not int or cap not in (4, 8) or len(desks) != 4):
            raise ValueError('invalid classroom boundary')
        if period%2 == 0:
            remaining = opening = cap
        elif opening != cap:
            raise ValueError('window changed')
        for seat, desk in enumerate(desks):
            fee, score, item = _item(desk)
            key = f'hb-{split}-{group}-{period}-{seat}'
            issued.append((key, fee > 0, fee, score, seat%2, item))
            remaining -= fee
        if remaining < 0:
            raise ValueError('overspent classroom budget')
    rows = validate(tuple(issued))
    for row, received in zip(rows, receipts, strict=True):
        if (type(received) is not tuple or row[:4] != received
                or any(type(a) is not type(b) for a, b in zip(row[:4], received, strict=True))):
            raise ValueError('changed classroom receipt')
    return rows
