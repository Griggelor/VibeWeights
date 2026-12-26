"""Public synthetic lessons, then blind inference in fresh interpreters."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

from study11bi2 import parameters
from vibeweights.assistant11bl import MODES, Notebook

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ('PRIVATE-TEST-A', 'PRIVATE-TEST-B')
SEEDS = (31, 32, 33, 34)


def world(seed):
    rng = random.Random(seed)
    levels = list(range(64))
    rng.shuffle(levels)
    # Both simulators share the same synthetic catalogue, not independent evidence.
    a, b, c = rng.randint(20, 32), rng.uniform(.2, .5), rng.uniform(11, 23)
    values = [round(a + b*x + c*(x/63)**2) for x in range(64)]
    specials = rng.sample(range(64), 8)
    for x in specials:
        values[x] += rng.choice((-9, 9))
    return levels[:32], levels[32:], values, specials


class Station:
    def __init__(self, values):
        self.values = values
        self.wire = []
        self.cost = {k: Counter(calls=0, outgoing=0, incoming=0) for k in ('teacher', 'check')}

    def __call__(self, payload):
        q = json.loads(payload)
        x = q['tariff']
        full = q['op'] == 'quote'
        fields = {'tariff', 'source', 'op', 'revision'} | ({'basket','fee'} if full else set())
        if set(q) != fields or q['revision'] != 1 or q['source'] not in ('ab'[x%2], 'check'):
            raise ValueError('Unapproved metadata')
        if full and (q['basket'], q['fee']) != ((37*x+11)%101, 4):
            raise ValueError('Non-public delegation')
        y = self.values[x]
        reply = (4 if q['basket'] < y else 0) if full else y
        raw = json.dumps(dict(q, value=reply), sort_keys=True, separators=(',', ':')).encode()
        self.wire.append((payload, raw))
        side = self.cost['check' if q['source'] == 'check' else 'teacher']
        side.update(calls=1, outgoing=len(payload), incoming=len(raw))
        return raw


# No imports from the trial, no goal values, no teacher. The SQLite authorizer
# rejects reads even of an empty lesson table. Local fee routing still uses BC.
_CHILD = """
import json,sys,time
start=time.process_time()
sys.path.insert(0,sys.argv[1])
from vibeweights.assistant11bl import Notebook
params,profiles,orders,blind=json.load(sys.stdin)
book=Notebook(sys.argv[2],offline=blind)
rows=[]
for x,basket in orders:
    for key in profiles:
        result=book.solve(key,x,basket,4,*params)
        rows.append(None if result is None else
                    [result.origin,result.threshold,result.value,result.rendered])
book.close()
print(json.dumps([rows,time.process_time()-start],allow_nan=False))
"""


def isolated(path, params, orders, blind):
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run([sys.executable, '-I', '-S', '-B', '-c', _CHILD,
                               str(ROOT / 'src'), str(path)],
                              input=json.dumps([params, PROFILES, orders, blind]), text=True,
                              capture_output=True, check=True, timeout=60, cwd=tmp)
    rows, cpu = json.loads(proc.stdout)
    if len(rows) != len(orders)*2:
        raise AssertionError('Missing orders')
    return rows, cpu


def evaluate(rows, orders, held, values, specials, learned, changed, mode):
    allowed = {'weights': {'weights'}, 'static': {'weights'}, 'notes': {'notes'},
               'nearest': {'notes', 'nearest'}, 'hybrid': {'notes', 'estimate'}}
    if len(rows) != len(orders)*2:
        raise AssertionError('Incomplete evaluation')
    scores = {group: Counter(correct=0, wrong=0, open=0, value_errors=0, format_errors=0,
                             threshold_exact=0, threshold_wrong=0, exception_cases=0,
                             exception_exact=0, boundary_errors=0) for group in ('new', 'old', 'pending')}
    origins = Counter()
    for i, out in enumerate(rows):
        x, basket = orders[i//2]
        score = scores['new' if x in held else 'old' if x in learned else 'pending']
        score['exception_cases'] += int(x in specials)
        if out is None:
            score['open'] += 1
            continue
        origin, threshold, value, rendered = out
        if (type(origin) is not str or origin not in allowed.get(mode, ())
                or type(threshold) is not int or not 0 <= threshold <= 100
                or type(value) is not int or value != (4 if basket < threshold else 0)
                or type(rendered) is not str
                or (origin == 'notes') != (mode in ('notes', 'nearest', 'hybrid') and x in learned)):
            raise AssertionError('Invalid inference result')
        origins[origin] += 1
        exact = threshold == values[x]
        score['threshold_exact' if exact else 'threshold_wrong'] += 1
        score['exception_exact'] += int(x in specials and exact)
        # Counterfactual only. Never pass the hidden cutoffs to the child.
        score['boundary_errors'] += sum((basket_test >= threshold) != (basket_test >= values[x])
                                        for basket_test in (values[x]-1, values[x]))
        expected = 0 if basket >= values[x] else 4
        style = '{"answer": %d}' % value if i%2 == 0 and not changed else str(value)
        score['value_errors'] += int(value != expected)
        score['format_errors'] += int(rendered != style)
        score['correct' if value == expected and rendered == style else 'wrong'] += 1
    return dict(**scores, origins=origins)


def trial(mode, seed, params):
    lessons, held, values, specials = world(seed)
    # Fixed baskets around a broad range, independent of the hidden thresholds.
    orders = [(x, (17*x + 13*seed) % 80 + 10) for x in held + lessons]
    station = Station(values)
    cpu = time.process_time()
    start = time.perf_counter()
    snapshots = {}
    classroom = Counter(correct=0, open=0, wrong=0)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'book.db'
        with closing(Notebook(path, create=mode)) as book:
            book.set_profile(PROFILES[0], 'json', expected=0)
            book.set_profile(PROFILES[1], 'plain', expected=0)

        def probe(session):
            rows, cost = isolated(path, params, orders, mode not in ('notes', 'nearest', 'hybrid'))
            snapshots[str(session)] = evaluate(rows, orders, held, values, specials,
                                               lessons[:4*session], session > 4, mode)
            if mode == 'hybrid':
                # The alternative changes one unobserved cell, leaving the full
                # public transcript, profile and inference input unchanged.
                ambiguous = 0
                for i, out in enumerate(rows):
                    if out is None or out[0] != 'estimate':
                        continue
                    x, basket = orders[i//2]
                    alternate = values.copy()
                    alternate[x] = basket + 1 if values[x] <= basket else basket
                    if x not in held or any(alternate[k] != values[k] for k in lessons):
                        raise AssertionError('Changed evidence')
                    if (basket >= alternate[x]) == (basket >= values[x]):
                        raise AssertionError('No counterexample')
                    ambiguous += 1
                snapshots[str(session)]['unsupported_estimates'] = ambiguous
            return cost

        child_cpu = probe(0) if mode == 'weights' else 0.
        for session in range(1, 9):
            with closing(Notebook(path)) as book:
                if session == 5 and mode != 'static':
                    book.set_profile(PROFILES[0], 'plain', expected=1)
                for x in lessons[4*session-4:4*session]:
                    full = mode == 'full'
                    value = book.consult(x, station, public_quote=full)
                    if value is None:
                        classroom['open'] += 1
                    else:
                        expected = 4 if (37*x+11)%101 < values[x] else 0
                        quote = value if full else (0 if (37*x+11)%101 >= value else 4)
                        classroom['correct' if expected == quote else 'wrong'] += 1
            if session == 4 and mode == 'weights':
                child_cpu += probe(4)
        size = path.stat().st_size
        learning_cpu = time.process_time() - cpu
        final_cpu = probe(8)
    last = snapshots['8']
    hits = last['new']['correct'] + last['old']['correct']
    cost = sum(station.cost.values(), Counter())
    if len(station.wire) != (0 if mode == 'local' else 64):
        raise AssertionError('Help budget')
    return dict(classroom=classroom, snapshots=snapshots, cost=station.cost,
                calls_per_correct=cost['calls']/hits if hits else None,
                bytes_per_correct=(cost['outgoing']+cost['incoming'])/hits if hits else None,
                state_bytes=size, preparation_cpu_s=round(learning_cpu, 6),
                final_child_cpu_s=round(final_cpu, 6), diagnostic_child_cpu_s=round(child_cpu, 6),
                total_cpu_s=round(time.process_time()-cpu+child_cpu+final_cpu, 6),
                total_wall_s=round(time.perf_counter()-start, 6)), station.wire


def run():
    params = parameters()
    lines = []
    for seed in SEEDS:
        arms = {}
        reference = None
        for mode in MODES:
            arms[mode], wire = trial(mode, seed, params)
            if mode not in ('local', 'full'):
                if reference is None:
                    reference = wire
                if wire != reference:
                    raise AssertionError('Unequal subject information')
        lines.append(dict(seed=seed, arms=arms))
    def total(arm, part, metric, at='8'):
        return sum(line['arms'][arm]['snapshots'][at][part][metric] for line in lines)

    def gain(line):
        def exact(arm, at):
            return line['arms'][arm]['snapshots'][at]['new']['threshold_exact']
        return exact('weights','8') > max(exact('nearest','8'), exact('weights','4'))

    summary = {}
    for mode in MODES:
        paid = [cost for line in lines for cost in line['arms'][mode]['cost'].values()]
        calls = sum(c['calls'] for c in paid)
        volume = sum(c['incoming']+c['outgoing'] for c in paid)
        hits = total(mode,'new','correct') + total(mode,'old','correct')
        summary[mode] = dict(calls=calls, wire_bytes=volume, correct=hits,
                             wrong=total(mode,'new','wrong')+total(mode,'old','wrong'),
                             open=total(mode,'new','open')+total(mode,'old','open'),
                             calls_per_correct=calls/hits if hits else None,
                             bytes_per_correct=volume/hits if hits else None,
                             new_exact=total(mode,'new','threshold_exact'),
                             old_exact=total(mode,'old','threshold_exact'),
                             new_exception_exact=total(mode,'new','exception_exact'))
    result = dict(summary=summary, transfer_wins=sum(map(gain, lines)), teacher='simulated-catalogue-v1', sessions=8, public_lessons=32,
                  held_out=32, profiles=2, same_subject_transcript=True, lines=lines)
    if 'PRIVATE-' in json.dumps(result, allow_nan=False):
        raise AssertionError('Profile disclosure')
    return result


def run_hybrid():
    params = parameters()
    lines = []
    summary = {}
    for seed in range(131, 135):
        arms, reference = {}, None
        for mode in ('notes', 'weights', 'hybrid'):
            arms[mode], wire = trial(mode, seed, params)
            if reference is not None and wire != reference:
                raise AssertionError('Unequal subject information')
            reference = wire
            last = arms[mode]['snapshots']['8']
            counts = summary.setdefault(mode, Counter(correct=0, wrong=0, open=0, old_errors=0,
                                                       new_estimates=0, unsupported_estimates=0))
            for metric in ('correct','wrong','open'):
                counts[metric] += last['old'][metric] + last['new'][metric]
            counts['old_errors'] += last['old']['wrong']
            counts['new_estimates'] += last['new']['correct'] + last['new']['wrong']
            counts['unsupported_estimates'] += last.get('unsupported_estimates', 0)
        lines.append(dict(seed=seed, arms=arms))
    for mode, counts in summary.items():
        counts['loss'] = (10*counts['wrong']+counts['open'])/10
        if mode != 'hybrid':
            del counts['unsupported_estimates']
    return dict(exploratory=True, summary=summary, lines=lines)


if __name__ == '__main__':
    print(json.dumps(run_hybrid() if sys.argv[1:] == ['--hybrid'] else run(), allow_nan=False))
