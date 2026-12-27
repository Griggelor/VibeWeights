"""Reproduce the local ER/EU experiment. Timings go to stderr only."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from vibeweights.demand11eo import Workshop
from vibeweights.durable11er import sign
from vibeweights.portfolio11eu import assemble
from vibeweights.registry11ex import Registry
from vibeweights.retention11eq3 import pack

if __package__:
    from . import discover11eq as eq
    from .portfolio11eu import PATTERNS, pin, audit
else:
    import discover11eq as eq
    from portfolio11eu import PATTERNS, pin, audit

KEYS = {k: sha256(k.encode()).digest() for k in
        ('mentor', 'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'alias')}
PARENTS = {k: () for k in KEYS} | {'alpha': ('relay',), 'relay': ('origin',),
                                  'alias': ('origin',), 'origin': ()}


def registry(root, parents=PARENTS):
    return Registry(root/'host', root/'work', session='trial', scope=eq.SCOPE, budget=12,
                    seed=(('ofen warm', 'bakery'), ('ofen voll', 'bakery'),
                          ('wind stark', 'sailing'), ('wind frisch', 'sailing')),
                    offers=('ofen morgens', 'wind abends', 'ring blau'),
                    terms=eq.TERMS, cues=(eq.CUE,), teachers=KEYS, parents=parents)


def teach(course, reverse=False):
    s = course.create()
    term = eq.TERMS[int(reverse)]
    for _ in range(2):
        q = course.reserve(s.revision, 'mentor', 'eo')
        course.submit(q, term, sign(KEYS['mentor'], q, term))
        s = course.read()
    return s


def receipt(s, i, reverse=False, *, owner=None, topic=None, focus=None, phrase=None):
    topic = topic or eq.TOPICS[i]
    train, checks = eq.lesson(topic, reverse, 'counter')
    phrase = phrase or PATTERNS[i]
    train[2] = replace(train[2], text=phrase)
    checks[-1] = replace(checks[-1], text=topic[0]+' '+phrase)
    if focus:
        for j in (0, 1):
            train[j] = replace(train[j], focus=focus)
        checks = [checks[1], *checks[2:]]
    owner = owner or ('alpha' if i < 2 else 'epsilon')
    train = [replace(r, origin=owner) if r.origin == 'alpha' else r for r in train]
    return pack(Workshop(s.council), train, checks)


def install(course, s, raw, replaces=None):
    q = course.select(s.revision, pin(raw), replaces=replaces)
    return course.admit(q, raw)


def verify(s, expected):
    gold = assemble(Workshop(s.council), tuple(expected), tuple(pin(x) for x in expected))
    if (s.branch != gold or s.members != tuple(sorted(pin(x) for x in expected))
            or s.branch.active.council.pack() != gold.active.council.pack()):
        raise ArithmeticError('membership or joined branch diverged')


def overlap(s, reverse):
    raw = []
    split = []
    for i, (old, _, long) in enumerate(eq.TOPICS[:2]):
        topic = (old, 'ring', long)
        raw.append(receipt(s, i, reverse, topic=topic))
        split.append(receipt(s, i, reverse, topic=topic, focus=long))
    base = Workshop(s.council)
    def join(rows):
        return assemble(base, tuple(rows), tuple(map(pin, rows)))
    try:
        join(raw)
    except ValueError as exc:
        if str(exc) != 'overlapping anchor':
            raise
    else:
        raise ArithmeticError('unsafe overlap')
    scores = []
    for rows in ([raw[0]], [raw[1]], split):
        branch = join(rows)
        scores.append([branch.ask(eq.SCOPE, word+' dort', eq.CUE).answer
                       for word in ('ring', 'brennschale', 'generatorwelle')])
    return scores


def exercise(root, reverse):
    c = registry(root)
    s = teach(c, reverse)
    splits = overlap(s, reverse)
    target = eq.TERMS[int(not reverse)]
    wanted = [[target, target, None], [target, None, target], [None, target, target]]
    if splits != wanted:
        raise ArithmeticError('split changed')
    rows = [receipt(s, i, reverse) for i in range(4)]
    for i, raw in enumerate(rows):
        s = install(c, s, raw)
        verify(s, rows[:i+1])
    full = audit(s.branch, reverse, set(range(4)))
    saved = (c.local/'course11er.json').read_bytes()
    # Correct one explicit veto without exposing an intermediate withdrawal.
    changed = receipt(s, 0, reverse, phrase='wartezeit vorbei')
    q = c.select(s.revision, pin(changed), replaces=pin(rows[0]))
    c = registry(root)
    if c.read().selection != q:
        raise ArithmeticError('lost reservation')
    s = c.admit(q, changed)
    verify(s, [changed, *rows[1:]])
    answers = [s.branch.ask(eq.SCOPE, 'ofen jetzt '+p, eq.CUE).answer
               for p in (PATTERNS[0], 'wartezeit vorbei')]
    if answers != [eq.TERMS[int(reverse)], None]:
        raise ArithmeticError('wrong correction')
    s = c.replace_source(s.revision, 'origin', 2)
    (c.local/'course11er.json').write_bytes(saved)
    s = registry(root).read()
    if not s.repaired or s.used != 2 or s.parent_revision != 4:
        raise ArithmeticError('stale working copy')
    verify(s, rows[2:])
    remaining = audit(s.branch, reverse, {2, 3})
    s = c.withdraw(s.revision, pin(rows[2]))
    verify(s, rows[3:])
    single = audit(s.branch, reverse, {3})
    s = c.replace_source(s.revision, 'mentor', 2)
    verify(s, [])
    if s.council.wiring or s.parent_revision != s.revision:
        raise ArithmeticError('obsolete parent')
    return dict(reverse=reverse, split=splits, full=full, corrected=answers,
                after_origin=remaining, after_withdraw=single, final_revision=s.revision,
                final_tip=s.tip, charges=s.used)


def timing(fn):
    fn()
    samples = []
    for _ in range(5):
        start = perf_counter()
        fn()
        samples.append((perf_counter()-start)*1000)
    return [round(x, 3) for x in (min(samples), median(samples), max(samples))]


def growth(root):
    c = registry(root)
    s = teach(c)
    raw = receipt(s, 0)
    s = install(c, s, raw)
    base = Workshop(s.council)
    results = []
    for n in range(2, 129, 2):
        suffix = chr(97+n//26)+chr(97+n%26)
        changed = receipt(s, 0, phrase='wartezeit ende'+suffix)
        s = install(c, s, changed, replaces=pin(raw))
        raw = changed
        if n in (8, 32, 128):
            verify(c.read(), [raw])
            results.append(dict(changes=n, revision=s.revision, tip=s.tip,
                                work=(c.local/'course11er.json').stat().st_size,
                                db=c.path.stat().st_size,
                                rebuild_input=len(raw)+len(base.council.pack())))
            print(n, 'read_ms', timing(c.read), 'rebuild_ms',
                  timing(lambda: assemble(base, (raw,), (pin(raw),))), file=sys.stderr)
    return results


def run():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for sub in ('a', 'b', 'growth'):
            (root/sub).mkdir()
        return dict(runs=[exercise(root/'a', False), exercise(root/'b', True)],
                    growth=growth(root/'growth'))


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
