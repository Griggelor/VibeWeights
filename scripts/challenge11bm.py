"""Independent prequential evaluation through complete text dialogues."""
from dataclasses import dataclass
import json
import random
import time

from study11bc import OUT, parent
from vibeweights.outcomes11bl import OutcomePolicy
from vibeweights.practice11bl import Practice
from vibeweights.questions11bc import Conversation, read_policy

CONDITIONS = ('stable', 'aba', 'context', 'combined', 'noise')
ARMS = ('bc', 'bl', 'cumulative', 'half', 'switch', 'adaptive')
FAMILIES = ('fahrt', 'versand')
SEEDS = range(8)


@dataclass(frozen=True)
class Case:
    text: str
    facts: dict
    decisive: str | None
    gold: int


def case(family, x, world, positive, magnitude):
    if family == 'fahrt':
        speed = magnitude if positive or world else 0
        duration = 21 - magnitude if positive or not world else 0
        return Case(f'Fahrt Halt {x} s', {'zeit': f'{duration} s', 'tempo': f'{speed} m/s'},
                    None if positive else ('zeit' if world else 'tempo'), min(x, duration)*speed)
    fee = magnitude if positive or world else 0
    basket = x if not positive and world else x-1
    return Case(f'Versand Freigrenze {x} Euro',
                {'warenwert': f'{basket} €', 'porto': f'{fee} €'},
                None if positive else ('warenwert' if world else 'porto'),
                fee if basket < x else 0)


def stream(condition, seed):
    rng = random.Random(626703 + seed)
    for phase in range(3):
        block = []
        for j, family in enumerate(FAMILIES):
            scale = (1, 5)[j]
            split = (7 if seed % 4 < 2 else 13) * scale
            for high in (False, True):
                pool = [x for x in range(1, 20*scale + 1)
                        if (x > split) == high and x % 3 == phase]
                for i in range(12):
                    x = rng.choice(pool)
                    u = rng.random()
                    world = (seed+j) % 2
                    if condition in ('context', 'combined') and high:
                        world ^= 1
                    if condition in ('aba', 'combined') and phase == 1:
                        world ^= 1
                    world ^= int(u < (.5 if condition == 'noise' else .125))
                    block.append((phase, family, case(family, x, world, i < 4, rng.randint(1, 20))))
        rng.shuffle(block)
        yield from block


class Switch(Practice):
    """Keep the last first choice per pair, switch if an extra question was needed."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.last = {}

    def choose(self, options):
        group = self.pending_group = tuple(sorted(options))
        if len(group) == 1:
            return group[0]
        if group not in self.last:
            self.last[group] = self.rng.choice(group)
        return self.last[group]

    def execute(self, text):
        group = self.pending_group
        result = super().execute(text)
        if text.startswith('Angabe ') and result['kind'] == 'missing':
            self.last[group] = result['field']
        return result


class Half(Practice):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.groups = {}

    def choose(self, options):
        frame = self.frame
        midpoint = 10 if frame.family == 'fahrt' else 50
        high = next(iter(frame.facts.values())) > midpoint
        self.policy = self.groups.setdefault(high, OutcomePolicy(1.))
        return super().choose(options)


def parameters():
    _, lesson, anchor = parent()
    return anchor, lesson['reader'], read_policy(OUT / 'policy.json', anchor)


def agents(params, seed):
    from vibeweights.adaptive11bm import AdaptivePractice
    players = {'bc': Conversation(None, *params)}
    for arm, cls in zip(ARMS[1:], (Practice, Practice, Half, Switch, AdaptivePractice), strict=True):
        players[arm] = cls(*params, seed=370991+seed)
    players['cumulative'].policy = OutcomePolicy(1.)
    return players


def complete(agent, item, before):
    result = agent.execute(item.text)
    seen = []
    for step in (0, 1):
        field = result.get('field')
        expected_to = 'fachregel' if field == 'porto' else 'nutzer'
        if (result.get('kind') != 'missing' or 'value' in result or field in seen
                or field not in item.facts or result.get('to') != expected_to
                or f'Angabe {field} ' not in result['reply']):
            raise AssertionError('missing or misleading question')
        if before is not None and agent.updates != before + step:
            raise AssertionError('premature or missing update')
        seen.append(field)
        result = agent.execute(f'Angabe {field} {item.facts[field]}')
        if field == item.decisive:
            break
    if (result.get('kind') != 'result' or type(result.get('value')) not in (int, float)
            or result['value'] != item.gold or result['reply'] != str(item.gold)):
        raise AssertionError('incorrect or incomplete result')
    if before is not None and agent.updates != before + 1:
        raise AssertionError('incorrect feedback count')
    return seen[0], len(seen)


def session(condition, seed, params):
    players = agents(params, seed)
    costs = {arm: {family: [0]*3 for family in FAMILIES} for arm in players}
    prefix = []
    for i, (phase, family, item) in enumerate(stream(condition, seed)):
        for arm, agent in players.items():
            first, count = complete(agent, item, None if arm == 'bc' else i)
            costs[arm][family][phase] += count
            if i <= 48:
                prefix.append(first)
    return costs, prefix


def totals(row):
    return {arm: sum(map(sum, row[arm].values())) for arm in ARMS}


def run():
    started = time.process_time()
    params = parameters()
    runs = {c: [] for c in CONDITIONS}
    for seed in SEEDS:
        prefixes = {}
        for condition in CONDITIONS:
            row, prefixes[condition] = session(condition, seed, params)
            runs[condition].append(row)
        if prefixes['stable'] != prefixes['aba'] or prefixes['context'] != prefixes['combined']:
            raise AssertionError('different choices before a change was observable')
    answers = {c: {a: sum(totals(r)[a] for r in rows) for a in ARMS} for c, rows in runs.items()}
    paired = {a: [sum(totals(runs[c][s])[a] for c in CONDITIONS if c != 'noise')
                  for s in SEEDS] for a in ARMS}
    return dict(answers=answers, structured_by_seed=paired, runs=runs,
                cpu_s=round(time.process_time()-started, 3))


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
