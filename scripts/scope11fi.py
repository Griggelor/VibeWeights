"""Reproduce the scope intervention on synthetic EX copies. Timings on stderr."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from vibeweights.assess11fa import Head, encode, pin
from vibeweights.discovery11eq import Experience
from vibeweights.retention11eq3 import pack
from vibeweights.scope11fi import Scope

if __package__:
    from . import review11fc as fc
else:
    import review11fc as fc

lab = fc.lab
HEAD = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/assessment11fa/head11fa.json'
EXPECTED = '07e7bcf08131b2f0b5a4a3bb6c29d3268fb5b64413f75aab9d9838641d8eaf88'
SCOPE, CUE = lab.eq.SCOPE, lab.eq.CUE
LOST = ('ton', 'brennschale')
OTHERS = ('rad', 'generatorwelle', 'ofen', 'wind')
MIXED = tuple(text for a in LOST for b in OTHERS
              for text in (a+' '+b, b+' dort '+a+' '+a))
CONTROL = (*OTHERS, 'ofen wind', 'lager', 'kein rad', 'rad auftrag storniert')


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def ask(view, text):
    return view.ask(SCOPE, text, CUE)


def lessons(s, reverse, head):
    return tuple(fc.complaint(s.branch.base, lab.receipt(s, i, reverse), head) for i in range(2))


def setup(root, reverse, head):
    registry = lab.registry(root)
    s = lab.teach(registry, reverse)
    group = lessons(s, reverse, head)
    gate = group[0].gate(registry)
    v = gate.read()
    for review in group:
        v = gate.admit(v, review.raw, s.generations)
    return registry, group, gate, v


def compare(view, target, known):
    answers = [ask(view, t).answer for t in MIXED]
    truth = [term for _ in LOST for term in (target, known) for _ in range(4)]
    right = sum(a == b for a, b in zip(answers, truth, strict=True))
    silent = answers.count(None)
    return dict(calls=sum(ask(view, t).calls for t in MIXED),
                open_wrong=len(answers)-silent, cleared_right=right,
                cleared_wrong=len(answers)-silent-right, cleared_lost=silent,
                abstained=silent)


def successor(base, known, target):
    # No reused contexts from the withdrawn lesson. Two teachers and
    # two disjoint checks. The host chooses the curriculum, EQ the anchors.
    training = [Experience('ofen ton glasur trocken', CUE, target, 'epsilon'),
                Experience('ton glasur fertig', CUE, target, 'beta'),
                Experience('glasprobe pausiert', CUE, None, 'epsilon'),
                Experience('ofen trocken', CUE, known, 'beta')]
    checks = [Experience('ton geformt', CUE, target, 'gamma'),
              Experience('glasur haftet', CUE, target, 'delta'),
              Experience('ofen brennt', CUE, known, 'gamma'),
              Experience('ofen glasprobe pausiert', CUE, None, 'delta')]
    return pack(base, training, checks)


def trial(root, reverse, head):
    reg, (first, second), gate, v = setup(root, reverse, head)
    known, target = lab.eq.TERMS[::(-1 if reverse else 1)]
    before = v.portfolio.branch
    require(all(ask(before, t).reason == 'conflict' for t in MIXED), 'not a prior conflict')
    single = first.bind(reg, v)
    held, status = first.observe(reg, SCOPE, 'ton rad', CUE)
    require(status == 'verified' and held.reason == 'conflict', 'missing FC route')
    after = gate.withdraw(single)
    lab.verify(after.portfolio, [second.raw])
    plain = after.portfolio.branch
    scope = Scope(withdrawn=(first.member,))
    guard = scope.bind(reg, scope.read(reg))
    require(guard.missing == tuple(sorted(LOST)), 'unexpected anchors')
    require(all(ask(guard, t).reason == 'open_scope' for t in MIXED), 'unprotected mixture')
    require(all(ask(guard, t) == ask(plain, t) == ask(before, t) for t in CONTROL),
            'unrelated prediction changed')
    clear = scope.detach(reg, guard)
    require(all(ask(clear, t) == ask(plain, t) for t in MIXED + CONTROL), 'release failed')
    scores = {k: compare(view, target, known)
              for k, view in [('ex', plain), ('protected', guard), ('released', clear)]}
    require(scores['ex']['cleared_right'] == len(MIXED), 'wrong control')
    guard = scope.bind(reg, clear)
    # A new EQ3 proposal covers only one of the old anchors.
    new = successor(v.portfolio.branch.base, known, target)
    accepted = gate.admit(after, new, after.portfolio.generations)
    stale = scope.read(reg)
    require(stale.status == 'stale', 'old binding survived admission')
    active = scope.bind(reg, stale)
    lab.verify(active.portfolio, [new, second.raw])
    require(active.missing == ('brennschale',) and accepted.portfolio.used == v.portfolio.used == 2,
            'lost partial reservation or accounting')
    reasons = [ask(active, t).reason for t in MIXED]
    require(reasons == ['conflict']*8 + ['open_scope']*8, 'new head changed conflict')
    require(all(ask(active, t) == ask(before, t) for t in CONTROL), 'new head changed controls')
    probe = ['ton morgen', 'glasur draussen', 'brennschale morgen']
    require(all(ask(guard, t).answer is None for t in probe)
            and [ask(active, t).answer for t in probe] == [target, target, None],
            'failed partial recovery')
    data = json.loads(new)
    return dict(reverse=reverse, previous_conflicts=len(MIXED), controls=len(CONTROL),
                scores=scores, charges=v.portfolio.used, successor=dict(member=pin(new),
                training=len(data['training']), checks=len(data['checks']),
                restored=1, novel=1, missing=active.missing, conflicts=reasons.count('conflict'),
                guarded=reasons.count('open_scope'), tip=active.portfolio.tip))


def third(s, n):
    return lab.receipt(s, 2, phrase='schicht abgesagt '+chr(ord('a')+n))


def fingerprint(view):
    require(view.status == 'verified' and len(view.held) == 2, 'missing grouped reviews')
    return dict(stamp=view.stamp, tip=view.portfolio.tip, missing=list(view.missing),
                results=[[ask(view, t).answer, ask(view, t).reason]
                         for t in ('ton', 'rad', 'ofen', 'erz ofen', 'schmelztiegel wind', 'ton rad')])


def restart(root, n, head):
    reg = lab.registry(root)
    s = reg.read()
    group = lessons(s, False, head)
    return fingerprint(Scope(group[::-1], (pin(third(s, n)),)).read(reg))


def timing(fn):
    fn()
    samples = []
    for _ in range(3):
        start = perf_counter()
        fn()
        samples.append((perf_counter()-start)*1000)
    return [round(x, 3) for x in (min(samples), median(samples), max(samples))]


def growth(root, n, head):
    reg, group, gate, v = setup(root, False, head)
    s = v.portfolio
    previous = None
    for i in range(n+1):
        row = third(s, i)
        v = gate.admit(v, row, s.generations, replaces=previous)
        previous = pin(row)
    current = reg.withdraw(v.portfolio.revision, previous)
    raw = [r.raw for r in group]
    lab.verify(current, raw)
    require(s.branch == current.branch and current.used == 2, 'different active set')
    scope = Scope(group, (previous,))
    view = scope.bind(reg, scope.read(reg))
    report = fingerprint(view)
    require(report['results'] == [[None, 'review']]*2 + [['assistant', 'alias']]
            + [[None, 'open_scope']]*2 + [[None, 'conflict']], 'wrong scope')
    child = subprocess.run([sys.executable, '-B', '-W', 'error', __file__, '--read', str(root),
                            '--changes', str(n)], capture_output=True, check=True, timeout=45)
    require(json.loads(child.stdout) == report, 'different restart')
    with reg._authority() as (db, _, _):
        size, = db.execute('SELECT length(payload) FROM scope11fi').fetchone()

    def rebind():
        nonlocal view
        view = scope.bind(reg, view)

    print(n, 'ms', dict(ex=timing(reg.read), fi=timing(lambda: scope.read(reg)),
                        reopen=timing(lambda: scope.read(lab.registry(root))),
                        rebind=timing(rebind)), file=sys.stderr)
    require(scope.read(reg) == view, 'lost update')
    return dict(corrections=n, revision=current.revision, active=current.members,
                decisions=len(view.held), db=reg.path.stat().st_size,
                work=(reg.local/'course11er.json').stat().st_size, payload=size,
                active_bytes=sum(map(len, raw)), restart=report)


def run(head):
    trials, histories = [], []
    for reverse in (False, True):
        with TemporaryDirectory() as tmp:
            trials.append(trial(Path(tmp), reverse, head))
    for n in (0, 4, 16):
        with TemporaryDirectory() as tmp:
            histories.append(growth(Path(tmp), n, head))
    require(len({h['active'] for h in histories}) == 1, 'different active evidence')
    return dict(head=EXPECTED, trials=trials, histories=histories)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--read', type=Path)
    parser.add_argument('--changes', type=int)
    args = parser.parse_args()
    head = Head.unpack(HEAD.read_bytes(), EXPECTED)
    print(encode(restart(args.read, args.changes, head) if args.read else run(head)).decode())
