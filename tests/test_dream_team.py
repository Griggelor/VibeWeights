"""Contribution-based evolution: independent majority and intervention checks."""
from random import Random
import unittest

from vibeweights.dream_offline import Experience
from vibeweights.dream_team import START, improve, vote


class PortfolioTest(unittest.TestCase):
    def test_vote(self):
        rng = Random(31)
        for _ in range(20):
            rows = {rng.getrandbits(64):rng.randrange(6) for _ in range(8)}
            local = rng.getrandbits(64)
            answer = vote(local,list(rows.items())*3)
            for i in range(64):
                group = [m>>i&1 for m,n in rows.items() for _ in range(2**(5-n))]
                yes = sum(group)
                expected = int(yes*2>len(group)) if yes*2!=len(group) else (local>>i)&1
                self.assertEqual((answer>>i)&1,expected)
        self.assertEqual(vote(7,[(0,1),((1<<64)-1,1)]),7)

    def test_selection_and_separate_review(self):
        pool = tuple(f'{n*19%64:06b}' for n in range(32))
        def lesson(i):
            labels = [int(x[0]!=x[2]) for x in pool[:16]]+list(map(int,f'{i:08b}'))
            return Experience(pool,tuple(zip(pool[:24],labels,strict=True)))
        data = [lesson(i) for i in range(24)]
        original = improve(data,{},17)
        other = improve(data[:16]+[lesson(i^255) for i in range(16,24)],{},17)
        self.assertEqual(original['moves'],other['moves'])
        self.assertEqual(original['proposed'],other['proposed'])
        self.assertEqual(tuple(64-n for n in original['validation']),other['validation'])
        team = set(START)
        created = team.copy()
        value = original['initial']
        for moves in original['moves']:
            self.assertEqual(len(moves),4)
            for child,removed,before,after in moves:
                self.assertNotIn(child,created)
                created.add(child)
                self.assertEqual(value,before)
                if removed:
                    self.assertLess(after,before)
                    team.remove(removed)
                    team.add(child)
                else:
                    self.assertEqual(before,after)
                value = after
        self.assertEqual(value,original['final'])
        self.assertEqual(team,set(original['proposed']))
        for result in (original,other):
            a,b = result['validation']
            self.assertEqual(result['released'],result['proposed'] if b<a else START)
