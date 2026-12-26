"""Paired, prequential BO replay. Only this evaluator sees correct answers."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
from statistics import mean, pstdev

from transfer11bo import successor, panel, Trial, Adviser, TABLE, POLICY, MODES, ROOT
from vibeweights.bridge11bn import canonical
from vibeweights.usage11bp import select

ARMS = ('local', 'bo', 'frequency', 'prospective', 'capped')
SEEDS = range(92600, 92664)
PHASES = 'ABCADB'
MAIN = ('clean', 'independent', 'shared')


def stream(keys, seed, uniform):
    rng = random.Random(seed + 3000000)
    pool = rng.sample(keys, 64)
    for letter in PHASES:
        start = 16 * (ord(letter) - ord('A'))
        group = pool[start:start+16]
        for _ in range(96):
            hot = rng.randrange(5) != 0
            yield rng.choice(group if hot and not uniform else keys)


def play(trial, adviser, requests, history, board, arm):
    book = trial.book.fresh()
    stats = Counter()
    bought, used, accepted = set(), set(), set()
    previous = ()
    costs = [0] * len(PHASES)

    def purchase(plan, phase):
        for key, q in plan:
            if key in bought or book.revision + q > 12:
                raise AssertionError('duplicate or over budget')
            bought.add(key)
            for i in range(q):
                book.teach(key, 'AB'[i], board[key][i], book.revision, quorum=q)
            stats['conflicts'] += book.status(key)['state'] == 'conflict'
            costs[phase] += q

    if arm == 'bo':
        purchase(adviser.plan(history), 0)
        stats['searched'] += len(adviser.planner.effects)
    elif arm not in ARMS:
        raise ValueError('unknown arm')
    window = []
    for index, key in enumerate(requests):
        phase, offset = divmod(index, 96)
        if offset < 32:
            window.append(key)
        result = adviser.read(book, key)
        answer, local = result['candidate'], adviser.local[key][0]
        target = trial.labels[key]
        wrong = answer is not None and answer != target
        missed = answer is None and target is not None
        stats['reads'] += 1
        stats['wrong'] += wrong
        stats['missed'] += missed
        stats['base_errors'] += local != target
        stats['gained'] += local != target and answer == target
        stats['lost'] += local == target and answer != target
        stats['gap_to_wrong'] += wrong and local is None and target is not None
        stats['wrong_to_gap'] += missed and local is not None and local != target
        stats['changed'] += answer != local
        stats['veto'] += result['route'] == 'veto'
        stats['lesson'] += result['route'] == 'lesson'
        costs[phase] += 5 * wrong + missed
        if result['route'] == 'lesson':
            accepted.add(result['source'])
        used.update(p for p in adviser.b.links[key] if p in bought)
        if offset == 31:
            if arm in ('frequency', 'prospective', 'capped'):
                freq = arm == 'frequency'
                plan = select(adviser, history, window, bought, frequency=freq, cap=arm == 'capped')
                stats['searched'] += len(adviser.planner.effects) - len(bought)
                if previous:
                    # Same remaining keys and budget, only the observed window changes.
                    prior = select(adviser, history, previous, bought, frequency=freq, cap=arm == 'capped')
                    stats['different_plan'] += prior != plan
                    stats['new_selection'] += bool(dict(plan).keys() - dict(prior).keys())
                purchase(plan, phase)
            previous, window = window, []
    stats.update(calls=book.revision, purchases=len(bought), unused=len(bought-used),
                 never_accepted=len(bought-accepted), snapshot_bytes=len(book.snapshot()),
                 audit_calls=48 if arm in ('bo', 'prospective', 'capped') else 0)
    if (stats['reads'] != 576 or stats['lost'] + stats['base_errors'] !=
            stats['gained'] + stats['wrong'] + stats['missed'] or
            sum(costs) != stats['calls'] + 5 * stats['wrong'] + stats['missed']):
        raise AssertionError('accounting mismatch')
    return stats, costs


def summarize(rows, baseline):
    total = Counter()
    for counts, _ in rows:
        total.update(counts)
    values = [sum(c) for _, c in rows]
    delta = [v - sum(c) for v, (_, c) in zip(values, baseline, strict=True)]
    return dict(totals=dict(total), costs=values, phase_totals=list(map(sum, zip(*(c for _, c in rows)))),
                means={str(w): (total['calls'] + w*total['wrong'] + total['missed'])/len(rows)
                       for w in (2, 5, 10)}, with_audit=mean(values)+total['audit_calls']/len(rows),
                delta_local=dict(min=min(delta), max=max(delta), sd=round(pstdev(delta), 4),
                                 wins=sum(d < 0 for d in delta), losses=sum(d > 0 for d in delta)))


def evaluate(trial, adviser, uniform):
    modes = {}
    for mode in (*MODES, 'plausible'):
        data = {arm: [] for arm in ARMS}
        for seed in SEEDS:
            history, board = panel(mode, seed, trial)
            requests = tuple(stream(trial.keys, seed, uniform))
            for arm in ARMS:
                data[arm].append(play(trial, adviser, iter(requests), history, board, arm))
        modes[mode] = {arm: summarize(data[arm], data['local']) for arm in ARMS}
    costs = {arm: mean(modes[m][arm]['means']['5'] for m in MAIN) for arm in ARMS}
    passed = (costs['prospective'] < min(costs[k] for k in ARMS[:3]) and
              all(modes[m]['prospective']['means']['5'] <= modes[m]['local']['means']['5']
                  and modes[m]['prospective']['totals'].get('lost', 0) <= len(SEEDS) for m in MAIN))
    return dict(main=costs, passed=passed, modes=modes)


def run():
    graphs, rule, model = successor()
    rows = json.loads((ROOT/'tests/transfer11bo.json').read_bytes())
    results = {}
    for n, graph in graphs.items():
        trial, adviser = Trial(graph, rule, rows), Adviser(graph, rule, model)
        results[n] = dict(graph_bytes=len(canonical(graph)),
                          recurring=evaluate(trial, adviser, False),
                          uniform=evaluate(trial, adviser, True))
        print(n, results[n]['recurring']['main'], results[n]['uniform']['main'], flush=True)
    return dict(table=TABLE, model=POLICY, rule=sha256(rule.encode()).hexdigest(),
                first_seed=SEEDS.start, seeds=len(SEEDS), phases=PHASES, results=results,
                passed=all(v['recurring']['passed'] for v in results.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = run()
    with args.out.open('xb') as out:
        out.write(canonical(report)+b'\n')
