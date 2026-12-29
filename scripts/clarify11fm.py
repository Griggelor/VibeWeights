"""Paired synthetic question selection on FH and FI working copies."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__' and sys.argv[1:] == ['--replay']:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'src'),
                    str(Path(__file__).resolve().parent)]

from vibeweights import clarify11fm as fm, context11fh as context
from vibeweights.assess11fa import encode, pin
from vibeweights.contrast11ew2 import Review
from vibeweights.scope11fi import Scope
if __package__:
    from . import scope11fi as fi, context11fh as fh
else:
    import scope11fi as fi
    import context11fh as fh

S, C = fi.SCOPE, fi.CUE
ROOTS = fh.ROOTS['independent']
ARMS = ('continue', 'hold', *fm.FORMS, 'rule', 'learned', 'withdrawn', 'alias', 'disagree', 'both_wrong')
require = fi.require


def models(root, data):
    raw, receipt_pin, ew, ew_pin, eq, eq_pin, parent, member = data
    reader = context.restore(raw.encode(), receipt_pin, ROOTS, ew.encode(), ew_pin,
                             eq.encode(), eq_pin, parent)[0]
    snapshot = Scope(withdrawn=(member,)).read(fi.lab.registry(root))
    require(snapshot.status == 'verified', 'missing FI')
    return {'fh': (reader, receipt_pin), 'fi': (snapshot, None)}


def replay(root, data, requests, lessons, lesson_pin):
    require(pin(encode(lessons)) == lesson_pin, 'changed feedback')
    lessons = [(edge, tuple(a), tuple(b)) for edge, a, b in lessons]
    loaded = models(root, data)
    outputs = []
    for source, text, arm, raw, digest in requests:
        receipt = (raw.encode(), digest) if raw is not None else None
        origins = fh.ROOTS['alias'] if arm == 'alias' else ROOTS
        if arm == 'learned':
            _, path, focus = fm.inspect(*loaded[source], S, text, C)
            if focus:
                require(fm.choose(path, lessons) == (json.loads(raw)[2] if raw else None), 'lost question policy')
        outputs.append(list(fm.apply(*loaded[source], S, text, C, receipt, origins)))
    return outputs


def restart(root, data, requests, outputs, lessons):
    cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve()), '--replay']
    actual = json.loads(subprocess.check_output(cmd, cwd=root, input=encode([data, requests, lessons, pin(encode(lessons))]),
                                                timeout=60))
    require(actual == outputs, 'replay mismatch')
    return pin(encode(actual))


def environment(reverse):
    # Teaching observations refer to canonical reports. Examinations move the anchor.
    meanings = {}
    for anchor in ('ofen', 'ton'):
        for pair in ('sichtung gelungen', 'sichtung entfallen', 'messung gelungen',
                     'messung entfallen', 'lesung erledigt'):
            allow = (pair.endswith('gelungen') or pair.endswith('erledigt')) ^ reverse
            if pair.startswith('messung') and anchor == 'ton':
                allow = not allow
            meanings[anchor + ' ' + pair] = ('relation', allow)
    for anchor in ('wind', 'rad', 'generatorwelle', 'ofen'):
        for old in fi.LOST:
            meanings[anchor + ' ' + old] = ('residual', (old == 'ton') ^ reverse)

    def answer(focus, form, name):
        require(name in ('beta', 'delta'), 'unknown teacher')
        required, value = meanings[' '.join((focus.anchor, *focus.words))]
        return value if form == required else None
    return answer


def contact(focus, form, teacher):
    return tuple(teacher(focus, form, name) for name in ('beta', 'delta'))


def train(loaded, teacher):
    rows = []
    for source, text in [('fh', 'ofen lesung erledigt'), ('fh', 'ton lesung erledigt'),
                         ('fi', 'wind ton'), ('fi', 'wind brennschale')]:
        _, _, focus = fm.inspect(*loaded[source], S, text, C)
        rows.append((focus.edge, *(contact(focus, f, teacher) for f in fm.FORMS)))
    return tuple(rows)


def exam(reverse):
    known, new = fh.TERMS[::-1] if reverse else fh.TERMS
    for anchor, role in [('ofen', known), ('ton', new)]:
        for subject in ('sichtung', 'messung'):
            for verb in ('gelungen', 'entfallen'):
                positive = 'entfallen' if reverse else 'gelungen'
                if subject == 'messung' and anchor == 'ton':
                    positive = 'gelungen' if reverse else 'entfallen'
                yield 'fh', 'unknown', f'{subject} {verb} {anchor}', role if verb == positive else None
    for old in fi.LOST:
        for anchor in ('rad', 'generatorwelle', 'ofen'):
            clear = old == fi.LOST[int(reverse)]
            yield 'fi', 'irrelevant' if clear else 'ambiguous', old + ' ' + anchor, (
                (known if anchor == 'ofen' else new) if clear else None)


def measure(loaded, cases, lessons, teacher):
    rows, requests, outputs = [], [], []
    for source, group, text, expected in cases:
        model, revision = loaded[source]
        guarded, path, focus = fm.inspect(model, revision, S, text, C)
        plain = guarded if source == 'fh' else model.portfolio.branch.ask(S, text, C)
        row = dict(source=source, group=group, text=text, expected=expected, path=path,
                   arms={'continue': [plain.answer, plain.reason, plain.calls],
                         'hold': [None if focus else guarded.answer, path, guarded.calls]})
        selected = fm.choose(path, lessons) if focus else None
        row.update(form=selected, question=focus.question(selected) if selected else None,
                   votes={}, sizes={})
        for arm in ARMS[2:]:
            form = arm if arm in fm.FORMS else selected
            if arm == 'rule':
                form = {'outside': 'relation', 'open_scope': 'residual'}.get(path)
            origins = fh.ROOTS['alias'] if arm == 'alias' else ROOTS
            raw = digest = receipt = None
            if focus and form and arm != 'withdrawn':
                votes = contact(focus, form, teacher)
                if arm == 'alias':
                    votes = (not votes[0], not votes[0])
                if arm == 'disagree':
                    votes = (votes[0], not votes[0])
                if arm == 'both_wrong':
                    votes = (not votes[0], not votes[1])
                raw = fm.record(focus, form, votes, origins)
                digest = pin(raw)
                receipt = raw, digest
                row['sizes'][arm] = len(raw)
                row['votes'][arm] = votes
            out = list(fm.apply(model, revision, S, text, C, receipt, origins))
            row['arms'][arm] = out
            requests.append([source, text, arm, raw.decode() if raw else None, digest])
            outputs.append(out)
        rows.append(row)
    return rows, requests, outputs


def summary(rows, lessons):
    totals = {}
    for arm in ARMS:
        costs = dict(training=0, contacts=0, bytes=0, calls=0)
        if arm in ('learned', 'alias', 'disagree', 'both_wrong', 'withdrawn'):
            costs.update(training=len(lessons)*4, bytes=len(encode(lessons)))
        groups = {}
        for row in rows:
            stats = groups.setdefault(row['group'], dict(right=0, wrong=0, lost=0, silent=0))
            value, _, calls = row['arms'][arm]
            truth = row['expected']
            label = ('silent' if truth is None else 'lost') if value is None else (
                'right' if value == truth else 'wrong')
            stats[label] += 1
            costs['calls'] += calls
            paid = 'learned' if arm == 'withdrawn' else arm
            costs['contacts'] += len(row['votes'].get(paid, ()))
            costs['bytes'] += row['sizes'].get(arm, 0)
        totals[arm] = dict(groups=groups, costs=costs)
    return totals


def trial(root, reverse):
    (parent, _, eq, ew), _ = fh.ew.teach(fh.TOPICS[0], reverse)
    records = tuple(Review(word+' probe verlegt', word == 'ton', name)
                    for word in ('ofen', 'ton') for name in ('beta', 'delta'))
    raw = context.encode(pin(ew), records)
    reg, (first, _), gate, v = fi.setup(root, reverse, fi.Head.unpack(fi.HEAD.read_bytes(), fi.EXPECTED))
    after = gate.withdraw(first.bind(reg, v))
    group = Scope(withdrawn=(first.member,))
    guard = group.bind(reg, group.read(reg))
    data = [raw.decode(), pin(raw), ew.decode(), pin(ew), eq.decode(), pin(eq), parent, first.member]
    loaded = models(root, data)
    teacher = environment(reverse)
    lessons = train(loaded, teacher)
    rows, requests, outputs = measure(loaded, exam(reverse), lessons, teacher)
    checks = []
    for source, texts in [('fh', ['ofen probe verlegt', 'ton probe verlegt', 'ofen probe vertagt',
                                  'wind regatta', 'ofen probe verschoben']),
                          ('fi', fi.CONTROL)]:
        for text in texts:
            before, path, focus = fm.inspect(*loaded[source], S, text, C)
            result = fm.apply(*loaded[source], S, text, C, None, ROOTS)
            require(not focus and result == (before.answer, path, before.calls), 'control changed')
            checks.append([text, *result])
    digest = restart(root, data, requests, outputs, lessons)
    known, new = fh.TERMS[::-1] if reverse else fh.TERMS
    successor = fi.successor(v.portfolio.branch.base, known, new)
    gate.admit(after, successor, after.portfolio.generations)
    stale = group.read(reg)
    require(stale.status == 'stale', 'unchanged FI revision')
    active = group.bind(reg, stale)
    require(active.missing == ('brennschale',), 'wrong successor')
    for _, text, arm, old, oldpin in requests:
        if text == 'brennschale rad' and arm == 'learned':
            try:
                fm.apply(active, None, S, text, C, (old.encode(), oldpin), ROOTS)
            except ValueError as exc:
                require('different context' in str(exc), 'wrong rejection')
                break
    else:
        raise ArithmeticError('stale clarification survived')
    probes = [('fi', 'successor', t, None if t in ('ton rad', 'ton ofen') else new)
              for t in ('ton rad', 'ton ofen', 'ton morgen', 'glasur draussen')]
    more, queries, results = measure(models(root, data), probes, lessons, teacher)
    rows.extend(more)
    for row in rows:
        if row['source'] == 'fi' and row['group'] == 'successor':
            answer, status = group.observe(reg, S, row['text'], C)
            require(status == 'verified' and answer.answer == row['arms']['learned'][0], 'FI drift')
    return dict(reverse=reverse, lessons=lessons, controls=checks, rows=rows,
                totals=summary(rows, lessons), stamps=[guard.stamp, active.stamp],
                replay=[digest, restart(root, data, queries, results, lessons)], stale=stale.status,
                successor_bytes=len(successor), fh_bytes=len(raw), fh_pin=pin(raw))


def run():
    trials = []
    for reverse in (False, True):
        with TemporaryDirectory() as tmp:
            trials.append(trial(Path(tmp), reverse))
    return dict(schema='vw-fm-1', trials=trials)


if __name__ == '__main__':
    if sys.argv[1:] == ['--replay']:
        print(encode(replay(Path.cwd(), *json.load(sys.stdin))).decode())
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('usage: clarify11fm.py')
