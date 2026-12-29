"""Independent checks for choice, delayed evidence and actual applications."""
from collections import Counter
from dataclasses import replace
from itertools import islice, product
from unittest import TestCase
from unittest.mock import patch

from scripts import choice11gc as lab

from vibeweights import choice11gc as gc
from vibeweights.assess11fa import Case
from vibeweights.shared11ff import Offer


def offer(cue, check, teach, free='keep'):
    case = Case('lab', cue, 'north', 'south', 0, 1, 'pending', 0, False, 0., 0.)
    return Offer(case, free, (('check', check), ('teach', teach)))


class DelayedPlan(TestCase):
    def test_paid_key_is_not_available_under_a_second_slot(self):
        same = offer('north', 1., 1.)
        with self.assertRaises(ValueError):
            gc.decide((same, same), (0, 0), (1.,), ('check', 'keep'), 1, 4)

    def test_exact_fees_and_sunk_first_order_against_all_legal_bundles(self):
        first = ('teach', 'hold', 'keep', 'keep')
        gains = (offer('alpha', 3., -2.), offer('beta', 0.25, 0.5, 'hold'),
                 offer('gamma', 0.5, 0.75), offer('delta', -0.5, -0.75))
        prices = {'keep': 0, 'hold': 0, 'check': 1, 'teach': 2}
        for remaining, left in product((0, 2, 4, 8, 16), range(7)):
            def value(actions):
                total = 0
                paid = 0
                for index in (1, 2, 3):
                    a = actions[index]
                    paid += prices[a]
                    total += remaining*dict(gains[index].gains).get(a, 0)/2
                return total-paid, -paid
            possible = [('teach', *rest) for rest in product(
                ('hold', 'check', 'teach'), ('keep', 'check', 'teach'), ('keep', 'check', 'teach'))]
            best = max(value(a) for a in possible if -value(a)[1] <= left)
            chosen = gc.decide(gains, (0, 1, 0, 0), (0.5, 0.5), first, left, remaining)
            self.assertIn(chosen, possible)
            self.assertEqual(value(chosen), best)
            if remaining <= 4:
                self.assertEqual(chosen, first)

    def test_same_return_on_another_ticket_or_slot_cannot_supply_a_label(self):
        offers = (offer('west', 1., 0.), offer('east', 1., 0.), offer('extra', 1., 0.))
        args = ('1'*64, offers, 3, ('check', 'check', 'teach'), ('yes', 'yes', None))
        school = gc.School()
        first = school.open(*args)
        row = gc.Audit(first.key, 0, ('lab', 'west'), 'check', 'yes', True)
        with self.assertRaises(ValueError):
            school.settle(first.key, (row,))
        other = school.open(*args)
        self.assertNotEqual(first.key, other.key)
        second = replace(row, slot=1, key=('lab', 'east'))
        missing = replace(row, slot=2, key=('lab', 'extra'), action='teach', output=None, correct=None)
        for bad in (row, replace(second, binding=other.key), replace(second, action='teach'),
                    replace(second, key=row.key), replace(second, output='no'),
                    replace(second, correct=1), replace(missing, correct=False)):
            with self.assertRaises(ValueError):
                school.settle(first.key, (row, bad))
            self.assertFalse(any(school.samples.values()))
        school.settle(first.key, (missing, row))
        self.assertEqual([r for _, r in school.samples['check']], [1])
        self.assertEqual([r for _, r in school.samples['teach']], [0])
        with self.assertRaises(ValueError):
            school.settle(first.key, (second,))


class PaidTrial(TestCase):
    def test_change_the_future_only_after_commit_and_trace_each_actual_contact(self):
        models = lab.fr.fit.load()
        args = next(lab.cases([704]))
        seed, j, _, _, parent, _, kind, arrival = args
        before = parent.pack()
        blocks = tuple(lab.traffic(seed, j, kind))
        replacement = ((blocks[0][0],)*32,)*(20-arrival)
        request, verdict = lab.fr.fa.request, lab.fr.fa.current

        def observe(suffix):
            school = gc.School()
            paid, graded = [], []

            def stream(*_):
                for i, block in enumerate(blocks[:arrival] + suffix):
                    self.assertEqual(len(school.pending), int(i >= arrival))
                    yield block

            def contact(*params):
                self.assertFalse(school.pending)
                case, action = params[-2:]
                paid.append((case.key, action))
                return request(*params)

            def grade(*params):
                if school.pending:
                    graded.append(params[-1])
                return verdict(*params)

            with patch.object(lab, 'traffic', stream), patch.object(lab.fr.fa, 'request', contact), \
                    patch.object(lab.fr.fa, 'current', grade):
                key, events, stats = lab.learn_one(school, models, *args)
            ticket = school.pending[key]
            self.assertEqual(stats[1], arrival)
            self.assertCountEqual(graded, [e.key for e in events if e.output is not None])
            self.assertCountEqual(paid, [(k, action) for _, k, action, _, _ in ticket.items
                                         if action in ('check', 'teach')])
            self.assertEqual(len(paid), len({k for k, _ in paid}))
            self.assertEqual(stats[2], sum(2 if action == 'teach' else 1 for _, action in paid))
            self.assertTrue({e.key for e in events} <= {k for block in suffix for k in block})
            return ticket, paid, events

        base, paid, reports = observe(blocks[arrival:])
        changed, again, other = observe(replacement)
        self.assertEqual(base, changed)
        self.assertEqual(paid, again)
        self.assertNotEqual(reports, other)
        self.assertEqual(before, parent.pack())

    def test_paired_exam_preserves_each_period_if_the_supplier_reuses_a_list(self):
        models = lab.fr.fit.load()
        predictor = lab.fy.load()[0]
        heads = (gc.Head(((0.,)*gc.WIDTH,)*3),)*2
        seed, j, group, profile, parent, state, kind, when = next(lab.cases([752]))
        blocks = tuple(lab.traffic(seed, j, kind))

        def reused():
            buffer = []
            for block in blocks:
                buffer[:] = block
                yield buffer

        def trial(stream):
            trace = []
            rows = lab.episode(models, heads, predictor, seed, group, profile, parent, state,
                               stream, when, trace=trace)
            return trace, rows

        fixed, a = trial(blocks)
        changed, b = trial(reused())
        self.assertEqual(fixed, changed)
        self.assertEqual(a[2]['list'], b[2]['list'])
        self.assertEqual(a, b)

    def test_fraction_of_expected_use_can_pay_for_the_last_check(self):
        # 8 periods x 32 applications split across 20 cues give 12.8 uses.
        # A gain of 0.08 pays the fee with 1.024, but not after flooring to 12.
        window = lab.Window((32,))
        for t in range(12):
            window.observe(t, (32,))
        heads = (gc.Head(((0.,)*gc.WIDTH,)*3),)*2
        plans = lab.choices(heads, lab.fy.load()[0], (offer('west', 0.08, 0.),),
                            (0,), window, ('keep',), 1, ('check',), 1)
        self.assertEqual(plans['direct'], ('check',))

    def test_reserved_starts_remain_disjoint_and_are_not_counted_twice(self):
        for run, first, foreign in ((lab.train, 704, 752), (lab.run, 752, 751)):
            for seeds in ([], [first, first], [foreign], [float(first)]):
                with self.subTest(run=run.__name__, seeds=seeds), self.assertRaises(ValueError):
                    run(seeds)

    def test_independent_application_and_price_ledger_for_both_deployments(self):
        seed, j, group, profile, parent, state, kind, when = next(islice(lab.cases([752]), 5, None))
        blocks = tuple(lab.traffic(seed, j, kind))
        cases, options = lab.fr.fk.inputs(seed, profile, parent, state)
        keys = [c.key for c in cases] + [o.case.key for o in options]
        hits = Counter(k for block in blocks for k in block)
        ep = lab.fr.ep
        truth = {k: ep.labels(seed, lab.fr.fa.turn_of(k[1]))[k] for k in hits}
        baseline = {k: parent.ask(ep.SCOPE, 'wiederholung '+ep.ROOTS[k[0]], k[1], *ep.TERMS).answer
                    for k in hits}
        ledger, trace = {}, []
        request = lab.fr.fa.request

        def contact(*args):
            case, action = args[-2:]
            reply = request(*args)
            self.assertEqual(ledger.setdefault((case.key, action), reply), reply)
            return reply

        def stream():
            for i, block in enumerate(blocks):
                self.assertEqual([e[0] for e in trace], [0] if i < when else [0, when])
                yield block

        with patch.object(lab.fr.fa, 'request', contact):
            limit, left, now, later = lab.episode(lab.fr.fit.load(), lab.load(), lab.fy.load()[0],
                seed, group, profile, parent, state, stream(), when, trace=trace)
        self.assertEqual(trace[0][1], trace[1][1])
        self.assertEqual(trace[0][2]['list'], trace[1][2]['list'])

        def answer(key, plan):
            action = plan.get(key, 'keep')
            if action == 'teach':
                return ledger[key, action]
            if action == 'hold' or action == 'check' and ledger[key, action] is not True:
                return None
            return baseline[key]

        for (at, first, plans), view in zip(trace, (now, later), strict=True):
            initial = dict(zip(keys, first, strict=True))
            reference = dict(zip(keys, plans['list'], strict=True))
            for arm, actions in plans.items():
                final = dict(zip(keys, actions, strict=True))
                paid = actions.count('check') + 2*actions.count('teach')
                self.assertLessEqual(paid, limit)
                expected = Counter(paid=paid, delayed=paid-limit+left if at else 0,
                                   teach=actions.count('teach'), own=actions[len(cases):].count('check'),
                                   changed=int(final != reference))
                for k, action in final.items():
                    if action in ('check', 'teach'):
                        expected['missing'] += int(ledger[k, action] is None)
                for t, block in enumerate(blocks):
                    for key in block:
                        target = truth[key]
                        actual = answer(key, initial if t < at else final)
                        old = answer(key, initial if t < at else reference)
                        status = 'open' if actual is None else 'right' if actual == target else 'wrong'
                        expected[status] += 1
                        if hits[key] <= 2:
                            expected['rare_'+status] += 1
                        if baseline[key] == target:
                            expected['before_right'] += 1
                            expected['lost'] += int(actual != target)
                        elif baseline[key] is not None:
                            expected['before_wrong'] += 1
                        if actual != old:
                            expected.setdefault('effect', t+1)
                            expected['different'] += 1
                            expected['gained'] += int(actual == target)
                            expected['displaced'] += int(old == target)
                self.assertEqual(view[arm], [expected[name] for name in lab.FIELDS], (at, arm))


class PooledOrders(TestCase):
    def test_exact_cost_and_minimal_movement_against_exhaustive_joint_plans(self):
        # Both tasks have identical keys. The first purchase is irreversible.
        # The second slot costs exactly two if used. The third allows one.
        anchor = offer('prior', 1., -2.)
        prices = {'keep': 0, 'hold': 0, 'check': 1, 'teach': 2}

        def task(n, left):
            review = offer('same', 0., 0., 'hold')
            teach = replace(review, gains=(('teach', 2.),))
            check = offer('other', -1., 0.)
            return (anchor, teach, check), (1, 0, 1), (.75, .25), ('teach', 'hold', 'keep'), left, n

        def all_plans(amount):
            choices = {}
            for second, third in product(('hold', 'teach'), ('keep', 'check', 'teach')):
                cost = prices[second] + prices[third]
                gain = 1.5*amount*int(second == 'teach') - .25*amount*int(third == 'check')
                choices['teach', second, third] = cost, gain
            return choices

        for n, m, left, right in product((.5, 1., 8.), (.5, 1., 8.), range(5), range(5)):
            alternatives = {}
            for a, (ca, ga) in all_plans(n).items():
                for b, (cb, gb) in all_plans(m).items():
                    if ca+cb == left+right:
                        alternatives[a, b] = ga+gb, -abs(ca-left)
            with self.subTest(n=n, m=m, left=left, right=right):
                result = gc.pool((task(n, left), task(m, right)))
                self.assertIn(result, alternatives)
                self.assertEqual(alternatives[result], max(alternatives.values()))

    def test_identical_key_in_one_task_stays_illegal_and_unreachable_cost_fails(self):
        o = offer('repeat', 0., 1.)
        teach = replace(o, gains=(('teach', 1.),))
        task = ((teach,), (0,), (1.,), ('keep',), 0, 1.)
        duplicate = ((o, o), (0, 0), (1.,), ('check', 'keep'), 1, 1.)
        odd = task[:4]+(1, 1.)
        with self.assertRaises(ValueError):
            gc.pool((task, duplicate))
        with self.assertRaises(ValueError):
            gc.pool((odd, task))
