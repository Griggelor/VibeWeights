"""Fit a small recurrent digit cell from exact whole-answer agreement.

The inductive bias is explicit: aligned decimal digits, nonnegative linear
projection, modulo readout and a quantized scalar memory. Neither the scan
direction, quantizer width nor the three weights are known. No task name,
reference solution, intermediate targets or examples survive in the model.
"""
from itertools import product

_DOMAINS = (range(-1, 2, 2), range(10), range(10), range(4), range(6, 15))


def _canonical(s):
    return (type(s) is str and s.isascii() and s.isdecimal()
            and (len(s) == 1 or s[0] != '0'))


def _columns(a, b):
    width = max(len(a), len(b))
    return tuple((ord(x) - 48, ord(y) - 48)
                 for x, y in zip(a.zfill(width), b.zfill(width)))


def _run(program, columns):
    step, left, right, feedback, scale = program
    state = 0
    out = []
    for x, y in columns[::step]:
        signal = left*x + right*y + feedback*state
        out.append(chr(48 + signal % 10))
        state = signal // scale
    digits = str(state) + ''.join(out[::step])
    return digits.lstrip('0') or '0'


def _supported(n, best, second):
    # Heuristic gates on independent votes and separation, not probabilities.
    return best >= 8 and 4*best >= n and best - second >= 2


def learn(rows, *, feedback=True):
    """Count each input once. Conflicting labels contribute no positive vote."""
    if type(feedback) is not bool:
        raise ValueError("feedback must be a boolean")
    gains = _DOMAINS[3] if feedback else (0,)
    labels = {}
    for a, b, y in rows:
        if not all(map(_canonical, (a, b, y))):
            raise ValueError('expected canonical unsigned decimal strings')
        key = a, b
        if key in labels and labels[key] != y:
            labels[key] = None
        else:
            labels[key] = y

    # An incorrect first emission precludes an exact match for *every*
    # feedback/scale in this group. No state labels or partial credit.
    data = [(_columns(a, b), y, y.zfill(max(len(a), len(b))))
            for (a, b), y in labels.items() if y is not None]
    best = second = 0
    winner = None
    for step, left, right in product(*_DOMAINS[:3]):
        possible = []
        for columns, y, padded in data:
            index = -1 if step == -1 else -len(columns)
            x, z = columns[index]
            if (left*x + right*z) % 10 == ord(padded[index]) - 48:
                possible.append((columns, y))
        if len(possible) <= second:
            continue
        for gain, scale in product(gains, _DOMAINS[4]):
            program = [step, left, right, gain, scale]
            score = sum(_run(program, cols) == y for cols, y in possible)
            if score > best:
                second, best, winner = best, score, program
            elif score > second:
                second = score
    n = len(labels)
    return dict(examples=n, matches=best, runner_up=second,
                program=winner if _supported(n, best, second) else None)


def solve(model, a, b):
    """Apply the serialized winner, abstaining on malformed or weak evidence."""
    if type(model) is not dict or not _canonical(a) or not _canonical(b):
        return None
    program = model.get('program')
    if type(program) is not list or len(program) != len(_DOMAINS):
        return None
    if not all(type(v) is int and v in domain for v, domain in zip(program, _DOMAINS)):
        return None
    evidence = [model.get(k) for k in ('examples', 'matches', 'runner_up')]
    if not all(type(v) is int for v in evidence):
        return None
    n, best, second = evidence
    if not (0 <= second <= best <= n and _supported(n, best, second)):
        return None
    return _run(program, _columns(a, b))
