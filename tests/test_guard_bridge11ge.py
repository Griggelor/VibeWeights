"""Independent GE bridge thresholds and the boundary of the missing activity."""
from collections import Counter
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from scripts import bridge11ge as lab
from vibeweights import bridge11ge as bridge
from vibeweights import transfer11ge as ge


WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
TIMES = ('heute', 'heute', 'morgen', 'morgen')
DONORS = {'A': (7, -4, 3, 0), 'B': (-8, 6, 2, -3)}
ZERO = tuple(sorted((word, 0) for word in WORDS))


def delivery(weights=DONORS):
    receiver = ge.Receiver('new', ZERO)
    for name, vector in weights.items():
        packet = bytes(c for i, value in enumerate(vector) for c in (i, 24+value))
        words = WORDS[:len(vector)]
        approval = receiver.approve('receive', name, words, packet.hex())
        receiver = receiver.receive(name, words, packet, approval)
    return receiver


def history(gap, votes):
    # Different physical reports reveal the same preferred action. Include
    # one opposing vote wherever possible, exercising the *net* threshold.
    rows, local = [], {gap: 0}
    for i, word in enumerate(WORDS):
        if word == gap:
            continue
        net = votes[word]
        positive = (4+net)//2
        negative = positive-net
        marks = [1]*positive + [-1]*negative + [0]*(4-positive-negative)
        for k, mark in enumerate(marks):
            action = ('geprueft', 'freigegeben')[k % 2]
            hits = 0 if not mark else 3 if mark == (-1)**k else 1
            rows.append((word+' '+TIMES[i], action, hits))
        local[word] = round(1500000*net/(positive+negative))
    return tuple(rows), tuple(sorted(local.items()))


def call(receiver, gap, block, local):
    approval = receiver.approve('bridge', gap, block, local)
    return bridge.decide(receiver, gap, block, local, approval)


def oracle(votes, gap, weights):
    margins, polarities, ledger = {}, {}, []
    active = {word for word, count in votes.items() if abs(count) >= 2}
    for name, vector in weights.items():
        signs = [votes[word]*vector[WORDS.index(word)] for word in active]
        yes, no = sum(x > 0 for x in signs), sum(x < 0 for x in signs)
        ledger.append((name, yes, no))
        margins[name] = yes-no
        polarities[name] = {(2, 0): 1, (3, 0): 1, (0, 2): -1, (0, 3): -1}.get((yes, no), 0)
    proposals = {name: v[WORDS.index(gap)] for name, v in weights.items()}
    return dict(full=sum(proposals.values()),
                simple=sum(v for k, v in proposals.items() if margins[k] == max(margins.values()) > 0),
                positive=sum(v for k, v in proposals.items() if polarities[k] == 1),
                selected=sum(v*polarities[k] for k, v in proposals.items())), tuple(ledger)


class MissingActivity(TestCase):
    def test_net_thresholds_and_ties_for_each_gap(self):
        receiver = delivery()
        reverse = {key: value[::-1] for key, value in DONORS.items()}
        for gap in WORDS:
            known = [w for w in WORDS if w != gap]
            for counts in product((-4, -2, -1, 0, 1, 2, 4), repeat=3):
                votes = dict(zip(known, counts))
                desired, ledger = oracle(votes, gap, DONORS)
                desired['swapped'] = oracle(votes, gap, reverse)[0]['selected']
                obtained = call(receiver, gap, *history(gap, votes))
                self.assertEqual(obtained, (desired, ledger), (gap, counts))

    def test_no_decision_from_unobserved_or_tied_activities(self):
        gap = WORDS[0]
        block, local = history(gap, dict.fromkeys(WORDS[1:], 0))
        result, ledger = call(delivery(), gap, block, local)
        self.assertEqual(ledger, (('A', 0, 0), ('B', 0, 0)))
        self.assertEqual(result, dict(full=-1, swapped=0, positive=0, simple=0, selected=0))

    def test_cannot_relabel_the_gap_or_admit_its_local_observations(self):
        gap, known = WORDS[0], WORDS[1:]
        block, local = history(gap, dict.fromkeys(known, 4))
        receiver = delivery()
        # Even with a new approval, local evidence must exclude the gap entirely.
        bad_local = tuple(sorted(dict(local, wartung=1).items()))
        for args in ((receiver, known[0], block, local),
                     (receiver, gap, block, bad_local),
                     (replace(receiver, local=bad_local), gap, block, local),
                     (receiver, gap, block[:-1], local),
                     (receiver, gap, (('betrieb morgen', 'geprueft', 1),)+block[1:], local),
                     (receiver, gap, block[:11]+(('wartung heute', 'geprueft', 1),), local),
                     (receiver, gap, block[:11]+block[:1], local),
                     (delivery(dict(DONORS, B=DONORS['B'][:3])), gap, block, local),
                     (receiver.withdraw('A', gap), gap, block, local)):
            with self.subTest(case=args), self.assertRaises(ValueError):
                call(*args)

    def test_approval_is_specific_to_receiver_and_feedback(self):
        receiver, gap = delivery(), 'betrieb'
        block, local = history(gap, dict.fromkeys(WORDS, 2))
        expected = receiver.approve('bridge', gap, block, local)
        for current, rows in ((replace(receiver, owner='other'), block),
                              (receiver, block[::-1])):
            with self.assertRaises(ValueError):
                bridge.decide(current, gap, rows, local, expected)

    def test_removing_either_source_preserves_the_other(self):
        gap = 'diagnose'
        block, local = history(gap, dict.fromkeys(WORDS, 2))
        receiver = delivery()
        for source in DONORS:
            remaining = receiver
            for activity in WORDS:
                remaining = remaining.withdraw(source, activity)
            other = delivery({s: v for s, v in DONORS.items() if s != source})
            self.assertEqual(call(remaining, gap, block, local), call(other, gap, block, local))


class PairedBridge(TestCase):
    def test_contact_budget_disallows_one_or_three_sources(self):
        host = lab.ft.restore(lab.ft.snapshot(False))
        for names in (('A',), ('A', 'B', 'C'), ('A', 'A')):
            with self.subTest(names=names), patch.object(lab.lab, 'ORIGINS', names), patch.object(lab, 'paid') as buy:
                with self.assertRaises((ValueError, ArithmeticError)):
                    lab.receive(host, 14034, 'shared', ZERO)
                buy.assert_not_called()

    def test_actual_gap_calibration_before_replay_with_disjoint_exploration(self):
        seed = 14033
        calls, stages, decisions, issued = [], [], [], []
        purchase = lab.ft.purchase
        choose = bridge.decide
        relaunch = lab.fz_study.restart
        issue = lab.token_urlsafe

        def token(size):
            issued.append(issue(size))
            return issued[-1]

        def paid(host, anchor, item, action, truth):
            value, cost = purchase(host, anchor, item, action, truth)
            self.assertEqual(cost, 2)
            calls.append((anchor, item, action))
            return value, cost

        def observe(receiver, gap, block, local, expected):
            decisions.append((receiver, gap, block, local))
            return choose(receiver, gap, block, local, expected)

        def replay(jobs):
            stages.append((len(calls), len(jobs), len(jobs[0][0])))
            return relaunch(jobs)

        with patch.object(lab.ft, 'purchase', paid), patch.object(bridge, 'decide', observe), \
                patch.object(lab, 'token_urlsafe', token), patch.object(lab.fz_study, 'restart', replay):
            report = lab.run([seed])

        # Two worlds share 18 own lessons and 18 exploration lessons.
        # Each receives two separately trained sources with 32 lessons.
        self.assertEqual(stages, [(164, 2, 14), (164, 2, 1)])
        self.assertEqual(len(calls), 164+2*14*16)
        self.assertEqual(calls[:6]+calls[134:146], calls[146:164])
        self.assertFalse({x[1] for x in calls[:164]} & {x[1] for x in calls[164:]})
        self.assertEqual(len(decisions), 6)
        for receiver, gap, block, local in decisions:
            self.assertIn(receiver.owner, issued)  # Only the opaque ID, no appended seed or world.
            self.assertEqual(dict(receiver.local)[gap], 0)
            self.assertEqual(dict(local)[gap], 0)
            self.assertEqual(Counter(row[0].split()[0] for row in block),
                             {w: 4 for w in WORDS if w != gap})
            self.assertEqual((gap, block, local), decisions[0][1:])
        self.assertEqual(len(set(issued)), 2)
        self.assertEqual({record[0].owner for record in decisions}, set(issued))
        self.assertEqual(len(report['rows']), 2)
        a, b = report['rows']
        self.assertEqual((a[2], a[7], a[8][:9]), (b[2], b[7], b[8][:9]))
        for row in (a, b):
            self.assertEqual(len(bytes.fromhex(row[3])), 16)
            vote, selected = (int(row[8][i], 16) for i in (4, -1))
            self.assertEqual((selected & ~vote, vote & ~selected),
                             (int(row[9], 16), int(row[10], 16)))
            changes = {j for j in range(80) if (selected ^ vote) >> j & 1}
            self.assertTrue(all(j//5 % 4 == row[2] for j in changes))

    def test_exploration_costs_exactly_four_reallocated_questions(self):
        for seed in range(14033, 14545):
            gap, ordinary = lab.curriculum(seed, False)
            second, explore = lab.curriculum(seed, True)
            self.assertEqual(gap, second)
            self.assertEqual(ordinary[:14], explore[:14])
            self.assertEqual(Counter(ordinary), {w: 6 for w in WORDS if w != gap})
            self.assertEqual(explore[14:], [gap]*4)
            self.assertEqual(sorted(Counter(explore).values()), [4, 4, 5, 5])

    def test_pairing_uses_seed_and_rejects_duplicate_or_unmatched_rows(self):
        # Both worlds are identical within each start. The preferred frequency
        # of release varies between starts. Every paired contrast is zero.
        def case(seed, world):
            hits = ['0'*20]*14
            hits[-1] = format(8 if seed == 14033 else 14, '020x')
            return [seed, world, 0, '00'*16, [[0, 2], [0, 2]], [1, 0, 0, 0, -1],
                    '0'*13+'1', hits[-1], hits, hits[-1], hits[0]]

        rows = [case(seed, world) for seed in (14033, 14034)
                for world in ('shared', 'independent')]
        self.assertEqual(lab.summary(rows)[1], [0]*6)
        self.assertEqual(lab.summary([rows[i] for i in (0, 3, 2, 1)])[1], [0]*6)
        other_gap = case(14033, 'independent')
        other_gap[2] = 1
        other_learner = case(14033, 'independent')
        other_learner[8][0] = other_learner[7]
        for group in (rows+rows[:2], rows[:3]+[case(14035, 'independent')],
                      [rows[0], other_gap], [rows[0], other_learner]):
            with self.assertRaises((ValueError, ArithmeticError)):
                lab.summary(group)
