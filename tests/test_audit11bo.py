"""Independent checks for transfer, paired teacher controls and loss accounting."""
from hashlib import sha256
from pathlib import Path
import json
import unittest
from unittest.mock import patch

import numpy as np

import compile11bo
import fit11bo
import study11bo
from vibeweights.bridge11bn import Bridge, canonical
from vibeweights.qwen11az import REV
from vibeweights.strategy11bo import History, Rule, cues


ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / 'docs/evidence/pt11/feedback11bn/decisions.json'
LESSONS = ROOT / 'tests/hidden11bn.json'


class TransferAudit(unittest.TestCase):
    def test_fit_with_only_parent_data_and_both_line_endings(self):
        # Deny reads of the successor's examples, reports and teacher tables.
        raw = {p: p.read_bytes().replace(b'\r\n', b'\n') for p in (PARENT, LESSONS)}
        with patch.object(Path, 'read_bytes', lambda p: raw[p]):
            expected = fit11bo.fit()
        with patch.object(Path, 'read_bytes', lambda p: raw[p].replace(b'\n', b'\r\n')):
            self.assertEqual(fit11bo.fit(), expected)
        raw[PARENT] += b' '
        with patch.object(Path, 'read_bytes', lambda p: raw[p]):
            with self.assertRaises(ValueError):
                fit11bo.fit()

    def test_regression_target_recomputed_by_teaching(self):
        # Replay every English intervention separately. Infer its cost delta from
        # actual downstream predictions. Solve via augmented least squares.
        rows = json.loads(LESSONS.read_bytes())
        features, delta = [], []
        for graph in json.loads(PARENT.read_bytes())['graphs'].values():
            bridge = Bridge(graph)
            targets = {}
            for row in rows:
                anchor = 'de' + row['de']
                for lang, word in row.items():
                    key = ('en' if lang == 'alias' else lang) + word
                    targets[key] = anchor if anchor in graph['anchors'] else None

            def cost(k):
                value = bridge.read(k)['candidate']
                if value is None:
                    return int(targets[k] is not None)
                return 5 * int(value != targets[k])

            for key, node in graph['nodes'].items():
                if not key.startswith('en'):
                    continue
                peers = [p for p, _ in node['peers'].values()
                         if graph['nodes'][p]['peers']['en'][0] == key]
                before = {p: cost(p) for p in peers}
                bridge.revise(key, targets[key], bridge.revision)
                for peer in peers:
                    delta.append(before[peer] - cost(peer))
                    features.append(cues(bridge, key, peer))
                bridge.revise(key, None, bridge.revision, forget=True)
        rule, count = fit11bo.fit()
        self.assertEqual(count, len(delta))
        design = np.vstack([features, np.eye(21)])
        beta, *_ = np.linalg.lstsq(design, np.r_[delta, np.zeros(21)], rcond=None)
        np.testing.assert_allclose(rule.weights, beta, atol=5.1e-9, rtol=0)

    def test_reject_substituted_teacher_graph_or_policy(self):
        # Pin a synthetic payload instead of requiring a downloaded BO table.
        _, groups = compile11bo.material()
        graphs = {str(n): dict(anchors=values, nodes={}, bytes=1) for n, values in groups.items()}
        record = dict(graphs=graphs, test=compile11bo.TEST, source=REV)

        class Input:
            def read_bytes(self):
                return canonical(record)

        with patch.object(study11bo, 'GRAPH_SHA', sha256(canonical(graphs)).hexdigest()):
            self.assertEqual(study11bo.checked(Input())[0], graphs)
            record['source'] = 'other'
            with self.assertRaises(ValueError):
                study11bo.checked(Input())
            record['source'] = REV
            graphs['75']['bytes'] += 1
            with self.assertRaises(ValueError):
                study11bo.checked(Input())
        rule, count = fit11bo.fit()
        record = dict(weights=list(rule.weights), links=count, format='value-1')
        self.assertEqual(study11bo.inherited(Input()), rule)
        record['weights'][0] += .01
        with self.assertRaises(ValueError):
            study11bo.inherited(Input())

    def test_excluded_anchor_vectors_cannot_change_compressed_graph(self):
        words, groups = compile11bo.material()
        self.assertEqual({k: len(v) for k, v in words.items()},
                         dict(de=100, en=125, fr=100, it=100))
        self.assertLess(set(groups[50]), set(groups[75]))
        self.assertLess(set(groups[75]), set(groups[100]))
        # Small non-degenerate input exercises the real projection, including centering.
        keys = sorted(lang + word for lang, values in words.items() for word in values[:15])
        anchors = [key for key in keys if key.startswith('de')][:10]
        vectors = np.random.default_rng(42).normal(size=(len(keys), 80))
        keep = [i for i, key in enumerate(keys) if key in anchors or not key.startswith('de')]
        expected = compile11bo.graph([keys[i] for i in keep], vectors[keep], anchors, np.ones(9))
        self.assertEqual(compile11bo.graph(keys, vectors, anchors, np.ones(9)), expected)


def fixture():
    # One correct French proposal and one missing Italian proposal per anchor.
    # For the last four words French is wrong and the Italian gap is correct.
    letters = 'abcdefghijklmnop'
    anchors = ['de' + c for c in letters[:12]]
    nodes = {}
    rows = []
    for c in letters:
        rows.append(dict.fromkeys(('de', 'en', 'fr', 'it'), c))
        for lang in ('en', 'fr', 'it'):
            nodes[lang + c] = dict(raw='de' + c if 'de' + c in anchors else 'dea',
                                   mutual=lang == 'fr', learned=None, margin=.1,
                                   peers={p: [p + c, .2] for p in ('fr', 'it', 'en') if p != lang})
    return dict(anchors=anchors, nodes=nodes, bytes=123), rows


class PairedAudit(unittest.TestCase):
    def setUp(self):
        self.graph, self.rows = fixture()
        self.rule = Rule((1.9,) + (0.,) * 20)
        self.trial = study11bo.Trial(self.graph, self.rule, self.rows)

    def test_control_selection_blind_to_labels_and_consistent_with_bn(self):
        # Break every alignment to German. Choices must depend only on the
        # graph, audited history and random seed, even for the learned arm.
        shuffled = [dict(row, de=other['de'])
                    for row, other in zip(self.rows, reversed(self.rows), strict=True)]
        other = study11bo.Trial(self.graph, self.rule, shuffled)
        self.assertNotEqual(other.labels, self.trial.labels)
        reference = Bridge(self.graph)
        order = []
        for i in range(12):
            key = reference.ask()
            order.append(key)
            reference.revise(key, None, i)
        for history in (History(24, 24, 24, 0), History(24, 17, 15, 0), History(24, 12, 12, 12)):
            plans = self.trial.plans(history, 72601)
            self.assertEqual(plans, other.plans(history, 72601))
            self.assertEqual(plans['bn'], [(k, 1) for k in order])
            self.assertEqual(plans['double'], [(k, 2) for k in order[:6]])
            self.assertEqual(len(plans['random']), 12)
            self.assertEqual(len(set(plans['random'])), 12)

    def test_same_teacher_board_under_switch_and_separate_past(self):
        ideal = History(24, 24, 24, 0)
        labels = self.trial.labels
        anchors = self.trial.b.anchors
        errors = [0, 0, 0]
        for seed in range(72600, 72664):
            clean, correct = study11bo.sources('clean', seed, labels, anchors)
            past, shared = study11bo.sources('shared', seed, labels, anchors)
            switch, changed = study11bo.sources('switch', seed, labels, anchors)
            history, board = study11bo.sources('independent', seed, labels, anchors)
            self.assertEqual(clean, ideal)
            self.assertEqual(switch, ideal)
            self.assertEqual(shared, changed)
            self.assertEqual(past, History(24, past.first_ok, past.first_ok, 24 - past.first_ok))
            self.assertEqual(history.pairs, 24)
            self.assertEqual(set(board), {'en' + r['en'] for r in self.rows})
            for k, (a, b) in board.items():
                target = labels[k]
                self.assertEqual(correct[k], (target, target))
                self.assertEqual(shared[k][0], shared[k][1])
                for answer in (a, b, shared[k][0]):
                    if answer != target:
                        self.assertIn(answer, anchors)
                errors[0] += a != target
                errors[1] += b != target
                errors[2] += a != target and b != target
        # Fixed 1024 pairs. Catch correlated or missing errors, allowing
        # substantial sampling spread around 20%, 20%, 4%.
        for count, rate in zip(errors, (.2, .2, .04), strict=True):
            self.assertAlmostEqual(count / 1024, rate, delta=.06 if rate == .2 else .03)

    def test_all_arms_against_closed_form_paired_losses(self):
        # Every accepted answer changes two predictions to the same value.
        # A wrong anchor loses exactly one correct prediction. A disagreement
        # leaves both untouched, yet costs two calls.
        report = study11bo.run(self.trial)
        for mode in ('clean', 'independent', 'shared', 'switch'):
            block = report['studies'][mode]
            self.assertEqual(set(block), {'none', 'bn', 'random', 'double', 'trust', 'learned'})
            for i, seed in enumerate(range(72600, 72664)):
                history, board = study11bo.sources(mode, seed, self.trial.labels, self.graph['anchors'])
                for arm, actions in self.trial.plans(history, seed).items():
                    calls = second = conflicts = gains = losses = 0
                    wrong, missed = 4, 12
                    for key, q in actions:
                        calls += q
                        second += q == 2
                        a, b = board[key]
                        if q == 2 and a != b:
                            conflicts += 1
                            continue
                        label = 'de' + key[2:]
                        covered = label in self.graph['anchors']
                        missed -= covered
                        if a == (label if covered else None):
                            wrong -= not covered
                            gains += 1
                        else:
                            wrong += 2 if covered else 1
                            losses += 1
                    self.assertEqual(block[arm]['rows'][i],
                                     [calls, second, conflicts, wrong, missed, gains, losses],
                                     (mode, seed, arm))
            for result in block.values():
                self.assertEqual(len(result['rows']), 64)
                self.assertEqual(result['means'], [
                    sum(r[0] + r[4] + weight*r[3] for r in result['rows']) / 64
                    for weight in (2, 5, 10)])
        for arm, cost in report['means'].items():
            primary = [report['studies'][m][arm]['means'][1] for m in ('clean', 'independent', 'shared')]
            self.assertEqual(cost, sum(primary) / 3)
