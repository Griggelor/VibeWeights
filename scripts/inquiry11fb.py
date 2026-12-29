"""Paired simulated active learning on removable EW2 branches."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

if __name__ == '__main__' and sys.argv[1:] == ['--replay']:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from vibeweights.binding11ew import restore as replay
from vibeweights.contrast11ew2 import learn, pack, restore
from vibeweights.inquiry11fb import Reader, study

if __name__ != '__main__' or sys.argv[1:] != ['--replay']:
    if __package__:
        from . import binding11ew as ew, contrast11ew2 as ew2
        from .discover11eq import CUE, SCOPE, TERMS, TOPICS
    else:
        import binding11ew as ew, contrast11ew2 as ew2
        from discover11eq import CUE, SCOPE, TERMS, TOPICS

POLICIES = ('adaptive', 'frequency', 'random')
SEEDS = tuple(range(8))
BUDGET = 12


def inventory():
    pairs = [p.split() for p in ew2.PAIRS]
    return [s+' '+a for s, _ in pairs for a in [v for _, v in pairs]+['bestanden']
            if s+' '+a not in ew2.PAIRS]


def usage(topic, seed):
    rng = Random(seed)
    reports = []
    for phrase in inventory():
        reports.extend([topic[1]+' '+phrase] * rng.randrange(5))
    rng.shuffle(reports)
    return reports


def permit(phrase, inverted):
    # Simulated lexical convention. Include exceptions and a source conflict.
    value = phrase.endswith((' verlegt', ' bestanden')) or phrase == 'kontrolle verschoben'
    return value != inverted


def exam(topic, reverse, inverted):
    opposite = 'wind' if topic[0] == 'ofen' else 'ofen'
    old, new = TERMS[::-1] if reverse else TERMS
    for phrase in inventory():
        subject, action = phrase.split()
        allowed = permit(phrase, inverted) and phrase != 'inspektion verschoben'
        yield 'order', f'{action} {subject} {topic[2]}', new if allowed else None
        yield 'canonical', f'{topic[2]} {phrase}', new if allowed else None
        if allowed:
            yield 'stable', f'{opposite} {phrase}', old
            yield 'shift', f'{opposite} {phrase}', None
    for phrase, target in [('probe erledigt', new), ('kontrolle fehlgeschlagen', None),
                           ('sichtung entfallen', None), ('sichtung gelungen', new)]:
        yield 'novel', f'{topic[2]} {phrase}', target
    for cases in ew.panel(topic, reverse).values():
        for text, target in cases:
            yield 'previous', text, target


def observe(payload):
    raw, pin, ew_raw, ew_pin, eq_raw, eq_pin, parent, scope, cue, questions = payload
    args = ew_raw.encode(), ew_pin, eq_raw.encode(), eq_pin, parent
    reader = Reader(restore(raw.encode(), pin, *args))
    revoked = reader.revoke()
    guard = learn(replay(*args))
    if revoked != guard or guard.revoke().revoke().rollback().pin != parent:
        raise ArithmeticError('changed branch after revocation')
    rows = []
    for text in questions:
        prior = guard.decide(scope, text, cue)
        if revoked.decide(scope, text, cue) != prior:
            raise ArithmeticError('changed decision after revocation')
        result, path = reader.decide(scope, text, cue)
        if prior[1] != 'deferred' and (result, path) != prior:
            raise ArithmeticError('changed protected result')
        bare, direct = reader.gate.decide(scope, text, cue)
        rows.append([result.answer, result.reason, result.world, result.expert, path,
                     bare.answer, direct, prior[0].answer])
    return rows


def mark(score, actual, expected):
    if actual is None:
        score['lost' if expected is not None else 'abstained'] += 1
    else:
        score['right' if actual == expected else 'wrong'] += 1


def trial(binding, topic, seed, inverted, policy):
    calls = []

    def teacher(blocked, target, source):
        prefix, subject, action = target.split()
        if (blocked != f'{prefix} {subject} '+dict(p.split() for p in ew2.PAIRS)[subject]
                or binding.ask(SCOPE, blocked, CUE).reason != 'withheld'):
            raise ArithmeticError('invalid contrast')
        calls.append((blocked, target, source))
        phrase = subject+' '+action
        if phrase == 'inspektion verschoben':
            return source == 'beta'
        return permit(phrase, inverted)

    lessons, checks, asked = study(binding, usage(topic, seed), topic[:2], policy,
                                   f'choice-{seed}', BUDGET, teacher)
    if len(calls) != BUDGET or len(set(calls)) != BUDGET:
        raise ArithmeticError('incorrect review budget')
    return lessons, checks, asked


def run(seeds=SEEDS):
    history = Counter()
    scores, costs, traces, starts = {}, {}, [], {}
    payloads, expected = [], []
    for index, (topic, reverse) in enumerate(product(TOPICS, (False, True))):
        (parent, _, eq, raw), _ = ew.teach(topic, reverse)
        args = raw, ew2.pin(raw), eq, ew2.pin(eq), parent
        binding = replay(*args)
        old = learn(binding, *ew2.reviews(topic))
        for cases in ew2.panel(topic, reverse).values():
            for text, target in cases:
                mark(history, old.ask(SCOPE, text, CUE).answer, target)
        for inverted, policy in product((False, True), POLICIES):
            arm = ('inverse/' if inverted else 'normal/') + policy
            tally = scores.setdefault(arm, {})
            cost = costs.setdefault(arm, Counter())
            totals = starts.setdefault(arm, [0]*len(seeds))
            cases = list(exam(topic, reverse, inverted))
            for i, seed in enumerate(seeds):
                lessons, checks, asked = trial(binding, topic, seed+index*100, inverted, policy)
                receipt = pack(*args, lessons, checks)
                cost.update(responses=len(lessons)+len(checks), receipt_bytes=len(receipt),
                            recombined=sum(q.demand == 0 for q in asked),
                            conflicts=sum(a.permit != b.permit for a, b in zip(lessons, checks, strict=True)))
                traces.append([arm, index, seed, [q.target for q in asked]])
                payload = [receipt.decode(), ew2.pin(receipt), raw.decode(), args[1], eq.decode(),
                           args[3], parent, SCOPE, CUE, [t for _, t, _ in cases]]
                payloads.append(payload)
                rows = observe(payload)
                expected.append(rows)
                for (group, text, target), row in zip(cases, rows, strict=True):
                    if group == 'previous':
                        previous = binding.ask(SCOPE, text, CUE)
                        if row[:4] != [previous.answer, previous.reason, previous.world, previous.expert]:
                            raise ArithmeticError('changed EW decision')
                    mark(tally.setdefault(group, Counter()), row[0], target)
                    if group == 'order':
                        if text.startswith('bestanden '):
                            mark(tally.setdefault('new_action_subset', Counter()), row[0], target)
                        totals[i] += int(row[0] is not None and row[0] == target)
                        mark(tally.setdefault('without_order', Counter()), row[5], target)
                        mark(tally.setdefault('without_reviews', Counter()), row[7], target)
    with TemporaryDirectory() as work:
        cmd = [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--replay']
        actual = json.loads(subprocess.check_output(cmd, cwd=work, timeout=90,
                                                    input=json.dumps(payloads).encode()))
    if expected != actual:
        raise ArithmeticError('replay drift')

    def digest(data):
        return ew2.pin(json.dumps(data, separators=(',', ':')).encode())

    return dict(schema='vw-fb-1', seeds=list(seeds), branches=index+1, budget=BUDGET,
                ew2=history, costs=costs, scores=scores, order_right_by_seed=starts,
                choices=digest(traces), replay=digest(actual))


if __name__ == '__main__':
    if sys.argv[1:] == ['--replay']:
        print(json.dumps([observe(p) for p in json.load(sys.stdin)]))
    elif len(sys.argv) == 1:
        start = perf_counter()
        print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
        print(f'PT11FB {perf_counter()-start:.3f}s', file=sys.stderr)
    else:
        raise SystemExit('usage: inquiry11fb.py')
