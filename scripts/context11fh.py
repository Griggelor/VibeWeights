"""Paired, synthetic FH experiment. Replay sees no teacher or expected answers."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

REPLAY = __name__ == '__main__' and sys.argv[1:] == ['--replay']
if REPLAY:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from vibeweights.binding11ew import restore as replay
from vibeweights.context11fh import encode, readers, restore, study
from vibeweights.contrast11ew2 import learn

if not REPLAY:
    if __package__:
        from . import binding11ew as ew, inquiry11fb as fb
        from .contrast11ew2 import PAIRS, pin
        from .discover11eq import CUE, SCOPE, TERMS, TOPICS
    else:
        import binding11ew as ew, inquiry11fb as fb
        from contrast11ew2 import PAIRS, pin
        from discover11eq import CUE, SCOPE, TERMS, TOPICS

POLICIES = ('observed', 'mixed', 'free', 'random')
SEEDS = tuple(range(288, 296))
BUDGET = 24
ROOTS = {'independent': (('north',), ('south',)),
         'alias': (('north', 'beta'), ('north', 'delta'))}


def scenario(topic, key):
    phrases = fb.inventory()
    demand = Random('reports-' + key)
    # Condition only on marginal vocabulary coverage.
    for _ in range(1000):
        observed = demand.sample(phrases, 12)
        if set(' '.join(observed).split()) == set(' '.join(phrases).split()):
            break
    else:
        raise ArithmeticError('missing vocabulary')
    reports = [topic[1] + ' ' + p for p in observed for _ in range(demand.randint(1, 4))]
    demand.shuffle(reports)
    labels, noise = Random('meaning-' + key), Random('errors-' + key)
    truth, errors = {}, {}
    for action in sorted({p.split()[1] for p in phrases}):
        rows = [p for p in phrases if p.split()[1] == action]
        labels.shuffle(rows)
        patterns = [(True, True), (False, False), (False, True), (True, False)]
        if len(rows) == 5:
            patterns.append(labels.choice(patterns[2:]))
        for p, values in zip(rows, patterns, strict=True):
            truth[p] = values
            errors[p] = tuple(noise.randrange(5) == 0 for _ in values)
    return reports, truth, errors


def trial(binding, topic, key, scenario_data, policy, channel):
    reports, truth, errors = scenario_data
    denied = dict(p.split() for p in PAIRS)
    calls = set()

    def teacher(blocked, target, source):
        anchor, subject, action = target.split()
        if (blocked != f'{anchor} {subject} {denied[subject]}'
                or binding.ask(SCOPE, blocked, CUE).reason != 'withheld'
                or (target, source) in calls):
            raise ArithmeticError('invalid contrast or repeated contact')
        calls.add((target, source))
        index, phrase = topic[:2].index(anchor), subject + ' ' + action
        wrong = errors[phrase][index] and (source == 'beta' or channel == 'alias')
        return truth[phrase][index] != wrong

    records, asked = study(binding, reports, topic[:2], policy, 'ties-' + key,
                           BUDGET, teacher, ROOTS[channel])
    if len(calls) != BUDGET or calls != {(r.text, r.source) for r in records}:
        raise ArithmeticError('incorrect reply budget')
    return records, asked


def exam(topic, reverse, scenario_data, asked):
    reports, truth, _ = scenario_data
    observed = {text.split(' ', 1)[1] for text in reports}
    taught = {q.target.split(' ', 1)[1] for q in asked}
    roles = TERMS[::-1] if reverse else TERMS
    for p in fb.inventory():
        subject, action = p.split()
        for i, anchor in enumerate((topic[0], topic[2])):
            expected = roles[i] if truth[p][i] else None
            yield ('order', 'observed' if p in observed else 'unseen',
                   'asked' if p in taught else 'unasked',
                   'opposite' if truth[p][0] != truth[p][1] else 'stable'), (
                       f'{action} {subject} {anchor}'), expected
            yield ('canonical',), f'{anchor} {p}', expected
    for group, accept, deny in (
            ('new_action', 'probe erledigt', 'kontrolle fehlgeschlagen'),
            ('new_subject', 'sichtung verlegt', 'sichtung verschoben'),
            ('both_new', 'sichtung gelungen', 'sichtung entfallen')):
        yield (group,), topic[2] + ' ' + accept, roles[1]
        yield (group,), topic[2] + ' ' + deny, None
    for cases in ew.panel(topic, reverse).values():
        for text, expected in cases:
            yield ('previous',), text, expected


def observe(models, scope, cue, texts, parent):
    local, legacy, names = models
    base = local.gate.revoke()
    guard = learn(base)
    if any(m.revoke() != guard for m in models) or base.revoke().rollback().pin != parent:
        raise ArithmeticError('withdrawal changed parent')
    output = []
    for text in texts:
        before = guard.decide(scope, text, cue)
        decisions = [local.decide(scope, text, cue), legacy.decide(scope, text, cue),
                     names.decide(scope, text, cue)]
        if before[1] != 'deferred' and any(d != before for d in decisions):
            raise ArithmeticError('changed protected answer')
        prior = base.ask(scope, text, cue)
        if any(result.answer is not None and result != prior for result, _ in decisions):
            raise ArithmeticError('fabricated role')
        output.append([[r.answer, r.reason, r.world, r.expert, path]
                       for r, path in (*decisions, before, (prior, 'ew'))])
    return output


def restart(payload):
    raw, digest, origins, ew_raw, ew_pin, eq_raw, eq_pin, parent, scope, cue, texts = payload
    models = restore(raw.encode(), digest, tuple(map(tuple, origins)), ew_raw.encode(),
                     ew_pin, eq_raw.encode(), eq_pin, parent)
    return observe(models, scope, cue, texts, parent)


def score(tally, cases, rows):
    for (groups, _, expected), row in zip(cases, rows, strict=True):
        local, legacy, names, guard, old = row
        if groups[0] == 'previous' and any(r[:4] != old[:4] for r in row[:4]):
            raise ArithmeticError('changed EW decision')
        for group in groups:
            fb.mark(tally.setdefault(group, Counter()), local[0], expected)
        if groups[0] == 'order':
            for name, result in [('legacy', legacy), ('names', names), ('withdrawn', guard)]:
                fb.mark(tally.setdefault(name, Counter()), result[0], expected)
            tally.setdefault('paths', Counter())[local[-1]] += 1
            weight = 'history_heavy' if groups[1] == 'observed' else 'novelty_heavy'
            for mix in ('history_heavy', 'novelty_heavy'):
                for _ in range(3 if mix == weight else 1):
                    fb.mark(tally.setdefault(mix, Counter()), local[0], expected)


def run(seeds=SEEDS, topics=None):
    branches = list(product(TOPICS if topics is None else topics, (False, True)))
    scores, costs, starts, choices = {}, {}, {}, []
    payloads, expected = [], []
    for index, (topic, reverse) in enumerate(branches):
        (parent, _, eq, raw), _ = ew.teach(topic, reverse)
        args = raw, pin(raw), eq, pin(eq), parent
        base = replay(*args)
        for pos, seed in enumerate(seeds):
            key = f'{index}-{seed}'
            data = scenario(topic, key)
            for channel in ROOTS:
                for policy in POLICIES:
                    arm = channel + '/' + policy
                    records, asked = trial(base, topic, key, data, policy, channel)
                    chosen = [q.target for q in asked]
                    if policy == 'observed':
                        prefix = chosen[:3]
                    if policy == 'mixed' and chosen[:3] != prefix:
                        raise ArithmeticError('unpaired questions')
                    choices.append([arm, index, seed, chosen])
                    receipt = encode(args[1], records)
                    cases = list(exam(topic, reverse, data, asked))
                    texts = [text for _, text, _ in cases]
                    payloads.append([receipt.decode(), pin(receipt), ROOTS[channel],
                                     raw.decode(), args[1], eq.decode(), args[3],
                                     parent, SCOPE, CUE, texts])
                    models = readers(base, records, ROOTS[channel])
                    rows = observe(models, SCOPE, CUE, texts, parent)
                    expected.append(rows)
                    costs.setdefault(arm, Counter()).update(
                        responses=len(records), receipt_bytes=len(receipt),
                        recombined=sum(q.demand == 0 for q in asked),
                        conflicts=sum(a.permit != b.permit for a, b in
                                      zip(records[::2], records[1::2], strict=True)))
                    tally = scores.setdefault(arm, {})
                    old = tally.get('order', {}).get('right', 0)
                    score(tally, cases, rows)
                    starts.setdefault(arm, [0]*len(seeds))[pos] += tally['order']['right']-old

    with TemporaryDirectory() as work:
        cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve()), '--replay']
        actual = json.loads(subprocess.check_output(cmd, cwd=work, timeout=180,
                                                    input=json.dumps(payloads).encode()))
    if actual != expected:
        raise ArithmeticError('changed replay')
    return dict(schema='vw-fh-1', seeds=list(seeds), branches=len(branches), budget=BUDGET,
                costs=costs, scores=scores, order_right_by_seed=starts,
                choices=pin(json.dumps(choices).encode()), replay=pin(json.dumps(actual).encode()))


if __name__ == '__main__':
    if REPLAY:
        print(json.dumps([restart(p) for p in json.load(sys.stdin)]))
    elif not sys.argv[1:]:
        start = perf_counter()
        print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
        print(f'PT11FH {perf_counter()-start:.3f}s', file=sys.stderr)
    else:
        raise SystemExit('usage: context11fh.py')
