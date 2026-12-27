"""Independent PT11EV arithmetic audit. Only trained.json and value.json are read.

Recreate the experiment from its fixed design using the standard library.
The event reader is not executed. Journal digests are checked for consistency
between files, not independently reconstructed. Counterfactual purchases do
not feed back into the observed history.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import re
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean, median, pstdev

WORLDS = ('campus', 'kitchen', 'port', 'space')
TEACHERS = ('alpha', 'beta')
TERMS = ('doctor', 'pilot')
KEYS = tuple((w, channel) for w in WORLDS for channel in (0, 1))
GROUPS = ('stable', 'role', 'both', 'neutral')
DP = ('joint', 'recent', 'no_channel', 'no_quality')
BASIC = ('credit', 'periods', 'latest', 'silent', 'need', 'random')
ARMS = DP + ('ratio',) + BASIC
SEEDS = range(120, 136)
BUDGET = 6


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def check(actual, expected, label):
    # JSON comparison distinguishes counts from booleans and floating-point values.
    if encode(actual) != encode(expected):
        raise ValueError(f'{label}: got {str(actual)[:140]}, expected {str(expected)[:140]}')


def rng(seed, turn, stream):
    return Random(100000 * seed + 100 * turn + stream)


def cue(turn, channel):
    return 'nova' + chr(97 + turn) + 'ab'[channel]


def initial_model():
    """Fixed EL input, with all four original role assignments."""
    school = dict(schema='vw-eh-1', scope='tuition', labels=WORLDS,
                  sources=(*TEACHERS, 'local'), terms=TERMS,
                  cues=[cue(t, b) for t in range(20) for b in (0, 1)] + ['old'],
                  history=[[w, 'local', 'old', 1, TERMS[i % 2]] for i, w in enumerate(WORLDS)],
                  weights=[['anleger', 'port', 2], ['herd', 'kitchen', 2],
                           ['orbital', 'space', 2], ['seminar', 'campus', 2]])
    return dict(schema='vw-el-1', active=WORLDS, school=school)


def traffic(seed, turn, group, stream):
    layout = rng(seed, 0, 12)
    order = list(WORLDS)
    layout.shuffle(order)
    preferred = {w: layout.randrange(2) for w in order}
    weights = [1]*4 if group == 'neutral' else [10, 5, 2, 1]
    if group == 'both' and turn >= 10:
        weights.reverse()
    flip = int(turn >= 10 and group in ('role', 'both'))
    draw = rng(seed, turn, stream)
    threshold = .5 if group == 'neutral' else .8
    return Counter((w, (preferred[w] + flip + int(draw.random() >= threshold)) % 2)
                   for w in draw.choices(order, weights, k=32))


def update_periods(states, usage):
    """Update each possible start of the current period by sequential prediction.

    Multiplying one conditional probability per visit avoids using the
    log-gamma evidence calculation from the implementation under test.
    """
    alternatives = [(.1, [1]*4)] + [(.9*p, counts) for p, counts in states]
    posterior = []
    for mass, prior in alternatives:
        counts = prior.copy()
        for (world, _), n in usage.items():
            i = WORLDS.index(world)
            for _ in range(n):
                mass *= counts[i] / sum(counts)
                counts[i] += 1
        posterior.append((mass, counts))
    total = sum(p for p, _ in posterior)
    return [(p / total, counts) for p, counts in posterior]


def exhaustive(values, prices, budget=BUDGET):
    """Enumerate subsets independently of the dynamic programming planner."""
    keys = sorted(k for k in values if values[k] > 0)
    plans = (s for size in range(len(keys)+1) for s in combinations(keys, size))
    return min((s for s in plans if sum(prices[k] for k in s) <= budget),
               key=lambda s: (-sum(values[k] for k in s), sum(prices[k] for k in s), s))


def affordable(order, prices, budget=BUDGET):
    result = []
    for key in order:
        if prices[key] <= budget:
            result.append(key)
            budget -= prices[key]
    return tuple(result)


def ratio(values, prices, budget=BUDGET):
    order = sorted((k for k in values if values[k] > 0),
                   key=lambda k: (-values[k] / prices[k], k))
    return affordable(order, prices, budget)


class Experience:
    """Observed purchases only. Each entry supplies at most one current review."""
    def __init__(self):
        self.periods = [(1., [1]*4)]
        self.channels = Counter()
        self.reviews = []
        self.counts = dict(first=0, corrected=0, skipped=0, unused=0, pending=0)

    def update(self, turn, bought, teachers, mistakes, usage, draws):
        self.periods = update_periods(self.periods, usage)
        for k in KEYS:
            self.channels[k] = self.channels[k]/2 + usage[k]
        for k in bought:
            if draws[k] < .25:
                self.counts['skipped'] += 1
                continue
            self.counts['first' if turn < 19 else 'pending'] += 1
            if not usage[k]:
                self.counts['unused'] += 1
            provisional = draws[k] < .375 and bool(usage[k])
            if provisional:
                self.counts['corrected' if turn < 17 else 'pending'] += 1
            self.reviews.append((turn, k[0], teachers[k], mistakes[k], provisional, usage[k]))

    def ratings(self, turn):
        """Provisional signs count at ages one and two, then are replaced."""
        good, bad, signal, mass = Counter(), Counter(), Counter(), Counter()
        for t, w, source, error, inverted, uses in self.reviews:
            if t >= turn:
                raise ValueError('premature review')
            wrong = error != (inverted and turn - t <= 2)
            if uses:
                (bad if wrong else good)[source] += 1
            weight = 2 ** (-(turn-t-1)/3)
            signal[w] += weight * uses * (-4 if wrong else 1)
            mass[w] += weight
        return good, bad, signal, mass

    def choose(self, arm, seed, turn, teachers, prices):
        if arm == 'silent':
            return (), None
        if arm == 'random':
            queue = rng(seed, turn, 1)
            rows = [k for k in KEYS for _ in range(queue.randint(1, 6))]
            queue.shuffle(rows)
            order = list(dict.fromkeys(rows))
            rng(seed, turn, 24).shuffle(order)
            return affordable(order, prices), None
        good, bad, signal, mass = self.ratings(turn)
        states = [(1., self.periods[0][1])] if arm in ('latest', 'recent') else self.periods
        freq = {w: sum(p*c[i]/sum(c) for p, c in states) for i, w in enumerate(WORLDS)}
        if arm in BASIC:
            queue = rng(seed, turn, 1)
            need = {k: queue.randint(1, 6) for k in KEYS}
            if arm == 'need':
                freq = dict.fromkeys(WORLDS, 0)
            if arm == 'credit':
                prior = sum(signal.values())/max(1, sum(mass.values()))
                freq = {w: (signal[w]+prior)/(1+mass[w]) + (1+abs(prior))/sqrt(1+mass[w])
                        for w in WORLDS}
            order = sorted(KEYS, key=lambda k: (-freq[k[0]], -need[k], k))
            return affordable(order, prices), None
        values = {}
        for k, teacher in teachers.items():
            w = k[0]
            risk = (.5+bad[teacher])/(5+good[teacher]+bad[teacher])
            share = (1+self.channels[k])/(2+self.channels[w, 0]+self.channels[w, 1])
            values[k] = freq[w] * (.5 if arm == 'no_channel' else share) * (
                1 if arm == 'no_quality' else 1-5*risk)
        exact, greedy = exhaustive(values, prices), ratio(values, prices)
        return (greedy if arm == 'ratio' else exact), (exact, greedy)


def test_score(chosen, mistakes, exam):
    right = sum(exam[k] for k in chosen if not mistakes[k])
    wrong = sum(exam[k] for k in chosen if mistakes[k])
    return right, wrong, right - 4*wrong


def audit_row(group, arm, seed, row, report, switches):
    label = f'{group}/{arm}/{seed}'
    check([row['group'], row['policy'], row['seed'], report['seed']], [group, arm, seed, seed], label)
    check(len(row['turns']), 20, label+' turns')
    check(row['binding'], digest({k: v for k, v in row.items() if k != 'binding'}), label+' binding')
    for field in ('state', 'traffic', 'journal', 'binding', 'pending', 'reviews'):
        check(report[field], row[field], label+' '+field)
    if (type(row['state']) is not str or not re.fullmatch('[a-f0-9]{64}', row['state'])
            or any(type(row[k]) is not int or row[k] <= 0 for k in ('traffic', 'journal'))):
        raise ValueError(label+' invalid journal metadata')
    # Check declared control counts only. No language reader runs here.
    check(report['old'], 40, label+' retained controls')
    check(report['events'], 320 if seed == 120 else 0, label+' event controls')
    model = initial_model()
    reliable = rng(seed, 0, 14).choice(TEACHERS)
    experience = Experience()
    totals = Counter()
    trajectory = []
    for turn, (stamp, selected) in enumerate(row['turns']):
        where = f'{label}/{turn}'
        quote = rng(seed, turn, 13)
        teachers, prices = {}, {}
        for k in KEYS:
            teachers[k] = quote.choice(TEACHERS)
            prices[k] = quote.randint(1, 4)
        bought, alternatives = experience.choose(arm, seed, turn, teachers, prices)
        check(selected, [[w, cue(turn, b)] for w, b in bought], where+' selection')
        cost = sum(prices[k] for k in bought)
        if cost > BUDGET:
            raise ValueError(where+' excessive spending')

        # Only now generate teacher outcomes. Alternatives share these draws.
        draw = rng(seed, turn, 2)
        truth = {k: draw.randrange(2) for k in KEYS}
        mistakes = {}
        for i, k in enumerate(KEYS):
            risk = 1/32 if teachers[k] == reliable else 3/8
            mistakes[k] = group != 'neutral' and rng(seed, turn, 15+i).random() < risk
        for k in bought:
            w, channel = k
            answer = TERMS[(truth[k]+int(mistakes[k])) % 2]
            model['school']['history'].append([w, teachers[k], cue(turn, channel), 1, answer])
        check(stamp, digest(model), where+' model')
        errors = sum(mistakes[k] for k in bought)
        if turn < 10:
            totals.update(early_spend=cost, early_bought=len(bought), early_errors=errors)
        else:
            exam = traffic(seed, turn, group, 77)
            right, wrong, net = test_score(bought, mistakes, exam)
            totals.update(spent=cost, bought=len(bought), errors=errors,
                          right=right, wrong=wrong, open=32-right-wrong, net=net)
            trajectory.append(net)
            if group != 'neutral' and arm in switches:
                exact, greedy = alternatives
                switches[arm].update(rounds=1, changed=int(set(exact) != set(greedy)),
                                     exact=test_score(exact, mistakes, exam)[2],
                                     ratio=test_score(greedy, mistakes, exam)[2])
        feedback = rng(seed, turn, 25)
        experience.update(turn, bought, teachers, mistakes, traffic(seed, turn, group, 5),
                          {k: feedback.random() for k in KEYS})
    check(row['pending'], experience.counts.pop('pending'), label+' pending reports')
    check(row['reviews'], experience.counts, label+' reviews')
    check(report['choices'], digest([keys for _, keys in row['turns']]), label+' choices')
    check(report['model'], digest(model), label+' final')
    check(report['trajectory'], trajectory, label+' trajectory')
    for key, value in totals.items():
        check(report[key], value, label+' '+key)
    return totals['net']


def audit(root):
    trained = json.loads((root/'trained.json').read_bytes())
    report = json.loads((root/'value.json').read_bytes())
    check(report['schema'], 'vw-ev-1', 'schema')
    check(report['seeds'], list(SEEDS), 'seeds')
    check(report['budget'], BUDGET, 'budget')
    check(report['published'], 0, 'publication count')
    groups = report['groups']
    for table in (trained, groups):
        check(sorted(table), sorted(GROUPS), 'groups')
        for group in GROUPS:
            check(sorted(table[group]), sorted(ARMS), group+' controls')
    switches = {'joint': Counter(), 'ratio': Counter()}
    results = {}
    counts = Counter()
    for group in GROUPS:
        for arm in ARMS:
            records = trained[group][arm]
            summary = groups[group][arm]
            runs = summary['runs']
            check(len(records), len(SEEDS), 'training rows')
            check(len(runs), len(SEEDS), 'evaluation rows')
            scores = []
            for i, seed in enumerate(SEEDS):
                if group in ('role', 'both'):
                    check(records[i]['turns'][:10], trained['stable'][arm][i]['turns'][:10],
                          f'{group}/{arm}/{seed} early divergence')
                net = audit_row(group, arm, seed, records[i], runs[i], switches)
                scores.append(net)
                results[group, arm, seed] = net
                counts.update(rows=1, optimal=20*int(arm in DP), ratio=20*int(arm == 'ratio'),
                              basic=20*int(arm in BASIC))
            for key in ('net', 'right', 'wrong', 'open', 'spent', 'bought', 'errors'):
                check(summary[key], mean(r[key] for r in runs), f'{group}/{arm}/{key}')
            check([summary['low'], summary['high'], summary['sd']],
                  [min(scores), max(scores), pstdev(scores)], f'{group}/{arm} spread')

    def paired(arm, seed):
        return mean(results[g, arm, seed] for g in GROUPS if g != 'neutral')

    means = {arm: mean(v for (g, a, _), v in results.items() if a == arm and g != 'neutral')
             for arm in ARMS}
    check(report['mean'], means, 'overall means')
    check(report['passed'], means['joint'] > max(means[a] for a in BASIC), 'main criterion')
    check(report['beats_ratio'], means['joint'] > means['ratio'], 'secondary criterion')
    paired_stats = {}
    for arm in ('ratio', 'random'):
        differences = [paired('joint', s) - paired(arm, s) for s in SEEDS]
        paired_stats[arm] = dict(wins=sum(x > 0 for x in differences),
                                 ties=differences.count(0), median=round(median(differences), 6))
    return dict(schema='vw-counter-ev-1', checked=counts, mean=means,
                paired_joint_minus=paired_stats, fixed_history=switches)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='directory of a complete EV run')
    args = parser.parse_args()
    try:
        print(encode(audit(args.out)).decode())
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        parser.error(str(exc))
