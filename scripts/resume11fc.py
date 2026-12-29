"""Measure joint restart, changes and reference paths on local EX registries."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from vibeweights.cached11ex2 import Reader
from vibeweights.resume11fc import Resume

if __package__:
    from . import registry11ex as lab
else:
    import registry11ex as lab


def verify(s, member, payload):
    # Transport control. FA supplies its own semantic verifier.
    return payload == b'hold' and member in s.members


def trial(root, count, reverse, times):
    def measure(name, fn, *args, **kwargs):
        start = perf_counter_ns()
        value = fn(*args, **kwargs)
        times[name].append((perf_counter_ns()-start)/1e6)
        return value

    course = lab.registry(root)
    s = lab.teach(course, reverse)
    fc = Resume(course, verify)
    reader = Reader(lab.registry(root))
    rows = [lab.receipt(s, i, reverse) for i in range(count)]
    v = fc.read()
    for raw in rows[:-1]:
        v = fc.admit(v, raw, s.generations)
    v = measure('admit', fc.admit, v, rows[-1], s.generations)
    v = measure('bind', fc.bind, v, lab.pin(rows[0]), b'hold')
    restarted = measure('reopen', lambda: Resume(lab.registry(root), verify).read())
    if restarted != v or v.status != 'verified':
        raise ArithmeticError('lost assessment')
    storage = dict(sqlite=course.path.stat().st_size,
                   work=(course.local/'course11er.json').stat().st_size,
                   receipts=sum(map(len, rows)), payload=len(v.payload))

    def check(view, path):
        portfolio = view.portfolio
        observed, actual = reader.observe()
        if actual != path or portfolio != observed or course.read() != portfolio:
            raise ArithmeticError('wrong EX path or state')
        lab.verify(portfolio, rows)
        return lab.audit(portfolio.branch, reverse, set(range(count-len(rows), count)))

    full = check(v, 'verified')
    if (measure('ex', course.read) != v.portfolio
            or measure('ex2', reader.observe) != (v.portfolio, 'hit')
            or measure('fc', fc.read) != v):
        raise ArithmeticError('different repeated read')

    # Move the first contribution off the common ancestor. Leave its sibling
    # unchanged. Source replacement must remove only that sibling.
    changed = lab.receipt(s, 0, reverse, owner='epsilon')
    v = measure('correct', fc.admit, v, changed, s.generations, replaces=lab.pin(rows[0]))
    rows[0] = changed
    if v.status != 'empty' or check(v, 'verified') != full:
        raise ArithmeticError('wrong correction')
    v = fc.bind(v, lab.pin(changed), b'hold')
    after = measure('source', course.replace_source, v.portfolio.revision, 'origin', 2)
    stale = fc.read()
    if stale.status != 'stale' or stale.payload is not None or stale.portfolio != after:
        raise ArithmeticError('stale assessment escaped')
    if count > 1:
        del rows[1]
    lab.verify(after, rows)
    if reader.observe() != (after, 'verified'):
        raise ArithmeticError('stale reader')
    kept = lab.audit(after.branch, reverse, set(range(count))-{1})
    fresh = fc.bind(stale, lab.pin(changed), b'hold')
    final = measure('withdraw', fc.withdraw, fresh)
    del rows[0]
    remaining = check(final, 'verified')
    if final.status != 'empty' or final.portfolio.used != 2:
        raise ArithmeticError('unexpected charge or assessment')
    return dict(active=count, reverse=reverse, revision=final.portfolio.revision,
                final_tip=final.portfolio.tip, bytes=storage,
                full=full, corrected_source=kept, withdrawn=remaining)


def run():
    report = []
    for count in (1, 2, 4):
        times = defaultdict(list)
        for reverse in (False, True):
            with TemporaryDirectory() as tmp:
                expected = trial(Path(tmp), count, reverse, defaultdict(list))
            for _ in range(3):
                with TemporaryDirectory() as tmp:
                    if trial(Path(tmp), count, reverse, times) != expected:
                        raise ArithmeticError('trial drift')
            report.append(expected)
        stats = {key: [round(x, 4) for x in (min(v), median(v), max(v))] for key, v in times.items()}
        print(json.dumps(dict(active=count, n=6, ms=stats), sort_keys=True), file=sys.stderr)
    return report


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
