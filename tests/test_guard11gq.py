"""Independent checks for GQ masks, reallocation and actual post-purchase traffic."""
from dataclasses import replace
from itertools import product
from random import Random
from unittest import TestCase

from scripts import value11gq as lab
from vibeweights.assess11fa import Case, PRICE
from vibeweights.horizon11gg import Job, schedule
from vibeweights.shared11ff import Offer
from vibeweights.value11gq import Menu, WIDTH


def trial():
    gg = lab.gg
    models = lab.fr.fit.load(), gg.gc.load()[0], gg.gc.fy.load()[0]
    item = next(gg.gc.cases([450]))
    work = lab.Session(*models[:2], item, gg.gc.traffic(450, item[1], item[-2]))
    lab.experiment((work,), models[2], rng=Random(1))
    return work


class Guard(TestCase):
    def test_only_declared_positions(self):
        work = trial()
        for bad in (-1, True, len(work.pool)):
            with self.subTest(position=bad), self.assertRaises(ValueError):
                work.reward(bad)

    def test_positions_stay_bound_to_case_and_world(self):
        work = trial()
        original = (work.pool, work.seed, work.profile)
        for name, value in (('pool', tuple(reversed(work.pool))), ('seed', work.seed+1),
                            ('profile', 'other')):
            with self.subTest(field=name):
                work.pool, work.seed, work.profile = original
                setattr(work, name, value)
                with self.assertRaises(ValueError):
                    work.reward(0)

    def test_same_size_foreign_suffix(self):
        work = trial()
        i = next(i for i in range(len(work.pool)) if work.reward(i))
        before = work.reward(i)
        if hasattr(work, 'outcomes'):
            try:
                work.outcomes[work.pool[i].key] -= 1
                work.outcomes['other', 'absent'] += 1
            except TypeError:
                return
        try:
            self.assertEqual(work.reward(i), before)
        except ValueError:
            pass

    def test_independent_task_prices_and_foregone_free_answers(self):
        # The same names appear twice. Losing a good free answer is expensive in task two.
        offers = tuple(Offer(Case('test', word, 'one', 'two', 3, 5, 'pending', 1, False, 0., 0.),
                             'keep', (('check', 1.5), ('teach', 2.25))) for word in ('a', 'b', 'c'))
        a = Job(offers, (0, 1, 2), (.625, .25, .125), (.5, .5, .5), 16., 8., (.25, 0.))
        b = replace(a, risk=(.25, 1.), free_values=(1., 1., 1.))
        before = a, b
        after = tuple(replace(x, shares=x.shares[::-1]) for x in before)
        first, fixed = schedule(before, 1, 4)
        menu = Menu.propose(before, after, first, fixed, 4)
        offers_by_task = tuple(tuple(zip(*(p[j] for p in menu.plans))) for j in range(2))
        options = [set(row) for job in offers_by_task for row in job]
        locked = first[0]+first[1]

        def net(plan):
            spending = sum(PRICE[x]-PRICE[y] for x, y in zip(plan, locked, strict=True))
            if spending > 4:
                return -1000., 0
            value = -spending
            for i, choice in enumerate(plan):
                if choice == locked[i]:
                    continue
                j, pos = divmod(i, 3)
                exposure = 4*(before[j].shares[pos]+after[j].shares[pos])
                delta = dict(offers[pos].gains)[choice] if j == 0 else -1.
                value += exposure*delta
            return value, -spending

        chosen = menu.choose((0,)*WIDTH)
        self.assertEqual(chosen[1], first[1])
        self.assertEqual(net(chosen[0]+chosen[1]), max(map(net, product(*options))))
        self.assertNotEqual(chosen[0], first[0])
