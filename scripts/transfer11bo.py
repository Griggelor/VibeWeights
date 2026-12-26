"""Second, disjoint transfer. Keep the first failure and all controls visible."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from compile11bo import TRANSFER, ROOT, material
from study11bo import Trial, sources, EVIDENCE, inherited, REV, summary, MODES, COLUMNS
from vibeweights.bridge11bn import canonical, unique
from vibeweights.context11bo import Adviser, Filter

POLICY = '3a70c95cf184aa833eecb8537faffec5dd23875909ee0f2f4315e867b41245a7'
TABLE = 'f22a832595730425262e9450ec5f6435dbbb3eb8dd86874fb09f7fdde523743c'
START = 82600
ARMS = ('none', 'bn', 'learned', 'local', 'veto', 'advised')


def successor():
    _, anchors = material(True)
    record = json.loads((EVIDENCE/'transfer.json').read_bytes(), object_pairs_hook=unique)
    graphs = record['graphs']
    if (record['test'] != TRANSFER or record['source'] != REV
            or sha256(canonical(graphs)).hexdigest() != TABLE
            or {int(n): g['anchors'] for n, g in graphs.items()} != anchors):
        raise ValueError('different successor')
    model = Filter.load((EVIDENCE/'filter.json').read_bytes().rstrip())
    if sha256(model.encode()).hexdigest() != POLICY:
        raise ValueError('different filter')
    return graphs, inherited(EVIDENCE/'rule.json'), model


def panel(mode, seed, t):
    history, board = sources('shared' if mode == 'plausible' else mode, seed, t.labels, t.b.anchors)
    if mode == 'plausible':
        for k, (a, _) in list(board.items()):
            if a != t.labels[k]:
                candidates = [t.b.nodes[v]['raw'] for v in (k, *sorted(t.b.links[k]))]
                chosen = next((v for v in candidates if v != t.labels[k]), a)
                board[k] = (chosen, chosen)
    return history, board


class LocalRead:
    def __init__(self, book, adviser):
        self.book = book
        self.adviser = adviser
        self.vetoes = 0

    @property
    def revision(self):
        return self.book.revision

    def status(self, key):
        return self.book.status(key)

    def read(self, key):
        result = self.adviser.read(self.book, key)
        self.vetoes += result['route'] == 'veto'
        return result


def filtered(t, adviser, actions, board):
    view = LocalRead(t.book.fresh(), adviser)
    for k, q in actions:
        for i in range(q):
            view.book.teach(k, 'AB'[i], board[k][i], view.revision, quorum=q)
    row = t.measure(view, actions)
    return row + [view.vetoes]


def run(graph, rule, model, rows):
    t = Trial(graph, rule, rows)
    adviser = Adviser(graph, rule, model)
    results = {}
    for mode in (*MODES, 'plausible'):
        values = {k: [] for k in ARMS}
        for seed in range(START, START+64):
            history, board = panel(mode, seed, t)
            plans = t.plans(history, seed)
            for k in ('none', 'bn', 'learned'):
                values[k].append(t.play(plans[k], board)+[0])
            for k, actions in [('local', ()), ('veto', plans['learned']),
                               ('advised', adviser.plan(history))]:
                values[k].append(filtered(t, adviser, actions, board))
            for data in values.values():
                r = data[-1]
                if r[3]+r[4]+r[5]-r[6] != sum(values['none'][-1][3:5]):
                    raise AssertionError('score accounting')
        results[mode] = {}
        for k, data in values.items():
            block = summary([r[:7] for r in data])
            block['totals']['vetoes'] = sum(r[-1] for r in data)
            results[mode][k] = dict(**block, rows=data)
    costs = {k: sum(results[m][k]['means'][1] for m in MODES[:3])/3 for k in ARMS}
    return dict(means=costs, beats_prior=costs['advised'] < min(costs['none'], costs['learned']),
                teaching_helps=costs['advised'] < costs['local'], studies=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    graphs, rule, model = successor()
    rows = json.loads((ROOT/'tests/transfer11bo.json').read_bytes())
    results = {}
    for n, graph in graphs.items():
        r = run(graph, rule, model, rows)
        print(n, r['beats_prior'], r['teaching_helps'], r['means'])
        for m, block in r['studies'].items():
            print(m, [round(block[k]['means'][1], 3) for k in ARMS], block['advised']['totals'])
        results[n] = r
    with args.out.open('x') as out:
        json.dump(dict(table=TABLE, model=POLICY, first_seed=START,
                       columns=(*COLUMNS,'vetoes'), results=results),
                  out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
