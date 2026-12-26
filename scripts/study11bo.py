"""Paired source reliability experiment. Only this evaluator sees BO labels."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random

from compile11bo import ROOT, TEST, material
from bridge11bn import truth
from vibeweights.bridge11bn import Bridge, unique
from vibeweights.sources11bo import SourceBook
from vibeweights.qwen11az import REV
from vibeweights.strategy11bo import Planner, Rule, History

EVIDENCE = ROOT/'docs/evidence/pt11/inquiry11bo'
MODES = ('clean', 'independent', 'shared', 'switch')
ARMS = ('none', 'random', 'bn', 'double', 'trust', 'learned')
SEEDS = range(72600, 72664)
COLUMNS = ('calls', 'second', 'conflicts', 'wrong', 'missed', 'gained', 'lost')


RULE_SHA = '9c97025f0ce4407b5d61ffed5d6352d8b06f957c648a3fd188f52e82ff0ce62a'
GRAPH_SHA = '81b02dd00f2c925b64217c68081ab5543cdb8cedc064252b73a0947e949d8855'


def inherited(path):
    rule = Rule.from_report(path.read_bytes())
    if sha256(rule.encode()).hexdigest() != RULE_SHA:
        raise ValueError('different strategy')
    return rule


def checked(path):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    record = json.loads(raw, object_pairs_hook=unique)
    _, groups = material()
    if (record.get('source') != REV or record.get('test') != TEST or
            set(record['graphs']) != set(map(str, groups)) or
            sha256(json.dumps(record['graphs'], sort_keys=True, separators=(',', ':'),
                              allow_nan=False).encode()).hexdigest() != GRAPH_SHA):
        raise ValueError('wrong table')
    for n, anchors in groups.items():
        if anchors != record['graphs'][str(n)]['anchors']:
            raise ValueError('wrong anchors')
    return record['graphs'], sha256(raw).hexdigest()


def sources(mode, seed, labels, anchors):
    # Pre-sample all outcomes, regardless of query order. History has no BO examples.
    if mode not in MODES:
        raise ValueError('unknown source condition')
    def pair(rng, kind, good):
        if kind == 'clean':
            return good, good
        def draw():
            if rng.randrange(5):
                return good
            return rng.choice([k for k in anchors if k != good])
        a = draw()
        return a, draw() if kind == 'independent' else a
    past = random.Random(seed+1000000)
    old = 'clean' if mode == 'switch' else mode
    # Correct answer is a separate sentinel for the audited sample.
    audit = [pair(past, old, True) for _ in range(24)]
    history = History(len(audit), sum(a is True for a, _ in audit),
                      sum(a is True and b is True for a, b in audit),
                      sum(a == b and a is not True for a, b in audit))
    rng = random.Random(seed)
    board = {k: pair(rng, mode, labels[k]) for k in sorted(labels) if k.startswith('en')}
    return history, board


class Trial:
    def __init__(self, graph, rule, rows):
        self.b = Bridge(graph)
        self.book = SourceBook(graph)
        self.labels = truth(rows, self.b.anchors)
        if set(self.labels) != set(self.b.nodes):
            raise ValueError('different examples')
        self.keys = sorted(k for k in self.labels if not k.startswith('en'))
        self.english = sorted(k for k in self.labels if k.startswith('en'))
        self.prior = {k: self.b.baseline(k) for k in self.keys}
        self.planner = Planner(graph, rule)
        self.bn = sorted(self.planner.effects, key=lambda k: (-self.b.priority(k), k))[:12]
        self.trust = self.planner.plan(History(1, 1, 1, 0))

    def plans(self, history, seed):
        random_keys = random.Random(seed+2000000).sample(self.english, 12)
        return dict(none=(), random=[(k, 1) for k in random_keys],
                    bn=[(k, 1) for k in self.bn], double=[(k, 2) for k in self.bn[:6]],
                    trust=self.trust, learned=self.planner.plan(history))

    def measure(self, book, actions):
        if (len(set(k for k, _ in actions)) != len(actions) or
                book.revision != sum(q for k, q in actions) or book.revision > 12):
            raise AssertionError('budget or repetition')
        double = sum(q == 2 for _, q in actions)
        conflict = sum(book.status(k)['state'] == 'conflict' for k, _ in actions)
        wrong = missed = gained = lost = 0
        for k in self.keys:
            p = book.read(k)['candidate']
            target = self.labels[k]
            wrong += p is not None and p != target
            missed += p is None and target is not None
            gained += p == target and self.prior[k] != target
            lost += p != target and self.prior[k] == target
        return [book.revision, double, conflict, wrong, missed, gained, lost]

    def play(self, actions, board):
        book = self.book.fresh()
        for key, q in actions:
            for i in range(q):
                book.teach(key, 'AB'[i], board[key][i], book.revision, quorum=q)
        return self.measure(book, actions)


def price(row, w=5):
    return row[0] + w*row[3] + row[4]


def summary(rows):
    costs = [price(r) for r in rows]
    return dict(means=[sum(price(r, w) for r in rows)/len(rows) for w in (2, 5, 10)],
                range=[min(costs), max(costs)],
                totals=dict(zip(COLUMNS, map(sum, zip(*rows)), strict=True)))


def run(trial):
    studies = {}
    for mode in MODES:
        data = {k: [] for k in ARMS}
        for seed in SEEDS:
            history, board = sources(mode, seed, trial.labels, trial.b.anchors)
            for k, actions in trial.plans(history, seed).items():
                row = trial.play(actions, board)
                base = data['none'][-1] if k != 'none' else row
                if row[3]+row[4]+row[5]-row[6] != base[3]+base[4]:
                    raise AssertionError('score accounting')
                data[k].append(row)
        studies[mode] = {k: dict(**summary(rows), rows=rows) for k, rows in data.items()}
    avg = {arm: sum(studies[m][arm]['means'][1] for m in MODES[:3])/3 for arm in ARMS}
    passed = (avg['learned'] < min(avg[k] for k in ARMS[:4]) and
              all(studies[m]['learned']['means'][1] <= avg['none'] for m in MODES[:3]))
    return dict(criteria_met=passed, means=avg, studies=studies)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--table', type=Path, default=EVIDENCE/'decisions.json')
    parser.add_argument('--rule', type=Path, default=EVIDENCE/'rule.json')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    graphs, table = checked(args.table)
    rule = inherited(args.rule)
    rows = json.loads((ROOT/'tests/hidden11bo.json').read_bytes())
    results = {}
    for n, graph in graphs.items():
        r = run(Trial(graph, rule, rows))
        print(n, r['criteria_met'], r['means'])
        for m, block in r['studies'].items():
            print(m, [round(block[k]['means'][1], 3) for k in ARMS], block['learned']['totals'])
        results[n] = r
    with args.out.open('x') as out:
        json.dump(dict(table=table, rule=sha256(rule.encode()).hexdigest(),
                       columns=COLUMNS, first_seed=SEEDS.start, results=results),
                  out, allow_nan=False, separators=(',', ':'))
        out.write('\n')


if __name__ == '__main__':
    main()
