"""PT12L: keep proposals separate from independently reviewed decisions."""
from copy import deepcopy
from random import Random

from . import discover12, practice12, reason12


def probes(seed):
    """Cover both operand orders, boundaries, short and long inputs."""
    if type(seed) is not int:
        raise ValueError('integer seed required')
    rng = Random(1212000 + seed)
    pairs = [('1000', '1'), ('1', '9999'), ('0', '7'), ('6', '0')]
    for width in (5, 6, 9, 12):
        def number(n):
            return str(rng.randrange(10**(n-1), 10**n))
        a, b = number(width), number(width if width % 2 else width-2)
        pairs.append((a, b) if width < 9 else (b, a))
    return pairs


def screen(candidate, predict, review, *, seed=0, used=()):
    """No updates, retries or selection on the answers. Fail on the first veto."""
    pairs = probes(seed)
    seen = {tuple(q) for q in used}
    if any((a, b) in seen or (b, a) in seen for a, b in pairs):
        raise ValueError('review overlaps teaching')
    checks = []
    for a, b in pairs:
        answer = predict(candidate, a, b)
        if answer is None:
            return 'unsupported', checks
        if not discover12._canonical(answer):
            raise ValueError('invalid prediction')
        ok = review(a, b, answer)
        if type(ok) is not bool:
            raise ValueError('nonbinary review')
        checks.append(dict(a=a, b=b, guess=answer, accepted=ok))
        if not ok:
            return 'veto', checks
    return 'accepted', checks


def teach(parent, experience, confirm, *, review, seed=0, budget=80, portable=False):
    """Return a new session value. A rejected proposal never replaces the parent."""
    if (type(seed) is not int or type(portable) is not bool or not reason12.valid(parent)
            or (parent is not None and 'linear' not in parent)):
        raise ValueError('invalid lab configuration')
    previous = deepcopy(parent)
    trial = practice12.practice(deepcopy(previous), experience, confirm, seed=seed,
                                budget=budget, portable=portable)
    trace = trial['trace']
    status, checks = 'ambiguous', []
    if trace and trace[-1]['remaining'] == 1:
        proposal = deepcopy(trace[-1]['cell'])
        status, checks = screen(proposal, reason12.predict, review, seed=seed,
                                used=((row['a'], row['b']) for row in trace))
        if status == 'accepted':
            previous = proposal
    return dict(status=status, cell=previous, trace=trace, checks=checks)


def extend(cell, width, reviewed, review, *, seed=0):
    """Check a new width, using fresh operands. Caller keeps coverage per revision."""
    if (type(width) is not int or width<1 or type(seed) is not int
            or not reason12.valid(cell) or cell is None):
        raise ValueError('bad review request')
    if width in reviewed:
        return True
    rng = Random(seed + width*12040)
    def digits():
        return str(rng.randrange(1,10))+''.join(str(rng.randrange(10)) for _ in range(width-1))
    for a,b in [(digits(),'1'), ('1',digits()), (digits(),digits())]:
        value = reason12.predict(cell,a,b)
        if value is None:
            return False
        mark = review(a,b,value)
        if type(mark) is not bool:
            raise ValueError('nonbinary review')
        if not mark:
            return False
    return True


def compose(rows, confirm, *, review, seed=0, budget=8, active=True, prior=True, focused=False):
    """Return a checked child or None. Keep the parent separately."""
    from . import compose12
    rows = list(rows)
    trial = compose12.search(rows, confirm, seed=seed, budget=budget, active=active, prior=prior, focused=focused)
    model = trial['proposal']
    status, checks = 'ambiguous', []
    if model is not None:
        used = [(a,b) for a,b,_ in rows] + [(t['a'], t['b']) for t in trial['trace']]
        status, checks = screen(model, compose12.predict, review, seed=seed, used=used)
    return dict(**trial, status=status, checks=checks, cell=model if status=='accepted' else None)
