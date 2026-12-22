"""Offline teachers. Only a selected task and its two confirmed bits reach the pupil."""
from random import Random

from vibeweights.school10 import digest, require
from vibeweights.routes11o import POLICIES, execute

WORLDS = ('classic', 'plus', 'scale')


class Law:
    def __init__(self, world):
        require(world in WORLDS, 'unknown world')
        self.world = world

    def step(self, vector, drop=None):
        current, threshold, old, sign, amount, _ = vector
        margin = current-threshold
        if margin < 0:
            return old, 0
        change = sign*amount
        if self.world == 'plus':
            change += margin
        if self.world == 'scale':
            change *= margin
        return old+change, 1

    def outcome(self, episode):
        state, steps, goal = episode
        latest, earlier = state.copy(), state.copy()
        for index, (a, b, gate, sign, size) in enumerate(steps):
            left = earlier if self.world == 'plus' else latest
            right = earlier if self.world == 'scale' else latest
            result, hit = self.step((left[a], gate, right[b], sign, size, goal))
            earlier[b], latest[b] = latest[b], result
            if index == 0:
                first = hit
        return result, first

    def __call__(self, episode):
        value, bit = self.outcome(episode)
        return int(value >= episode[2]), bit


def example(rng, n, *, exam=False, chain=False):
    names = ('Nord', 'Süd', 'West', 'Ost') if exam else ('A', 'B', 'C')
    state = {k: rng.randint(55, 67) if exam else rng.randint(10, 22) for k in names}
    path = rng.sample(names, 3)
    steps = []
    for j in range(n):
        a, b = path[j:j+2] if chain else rng.sample(names, 2)
        steps.append((a, b, state[a]+rng.randint(-5, 4), rng.choice([-1, 1]), rng.randint(1, 5)))
    return state, steps, state[b]+rng.randint(-5, 5)


def materials(seed):
    rng = Random(f'pt11p-school/{seed}')
    rows = [example(rng, 1) for _ in range(32)] + [example(rng, 2, chain=True) for _ in range(8)]
    offers = [[example(rng, rng.randint(1, 6)) for _ in range(16)] for _ in range(6)]
    require(len({digest(x) for x in rows+sum(offers, [])}) == 136, 'duplicate task')
    return rows, offers


def panel(seed, world):
    rng = Random(f'pt11p-exam/{seed}/{world}')
    truth = Law(world)
    result, seen = {}, set()
    for name in ('single', 'novel', 'flip', 'stable'):
        pairs = name in ('flip', 'stable')
        quota = [16]*(2 if pairs else 4)
        cases = []
        for _ in range(50000):
            ep = example(rng, 1 if name == 'single' else rng.randint(7, 9), exam=True)
            a, b = truth(ep)
            key = a if pairs else 2*a+b
            if not quota[key] or digest(ep) in seen:
                continue
            if pairs:
                if not b:
                    continue
                state, steps, goal = ep
                src, dst, gate, sign, size = steps[0]
                other = state, [(src, dst, gate, -sign, size)]+steps[1:], goal
                opposite = truth(other)
                if (a != opposite[0]) != (name == 'flip') or digest(other) in seen:
                    continue
                seen.add(digest(other))
                cases.append(((ep, (a, b)), (other, opposite)))
            else:
                cases.append((ep, (a, b)))
            seen.add(digest(ep))
            quota[key] -= 1
            if not any(quota):
                break
        require(not any(quota), 'missing held-out cases')
        result[name] = cases
    return result


def witnesses(data, world):
    """Use ideal single-step arithmetic, leaving only PT11O storage variable."""
    law = Law(world)
    cases = data['novel'] + [case for pair in data['flip']+data['stable'] for case in pair]
    errors = [sum(execute(law, x, i) != labels for x, labels in cases) for i in range(len(POLICIES))]
    require((min(errors) == 0) == (world == 'classic'), 'missing separation witness')
    return errors


def render(episode, meanings, alternate=False):
    initial, steps, goal = episode
    verbs = {s: sorted(k for k, value in meanings.items() if value == s) for s in (-1, 1)}
    clauses = [f'Stand {name} {value}.' for name, value in initial.items()]
    changes = []
    for i, (src, dst, gate, sign, amount) in enumerate(steps):
        word = verbs[sign][i % len(verbs[sign])]
        if alternate:
            changes.append(f'{word} {dst} um {amount}, sobald {src} mindestens {gate} hat.')
        else:
            changes.append(f'Falls {src} ab {gate}, {word} {dst} um {amount}.')
    query = f'Ziel {dst} mindestens {goal}.'
    return ' '.join(([query]+clauses[::-1]+changes) if alternate else (clauses+changes+[query]))
