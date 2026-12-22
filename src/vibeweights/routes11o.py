"""Private numerical proposals and data flow hypotheses over controlled clauses."""
from math import tanh
import re

from .induction11o import Induction
from .sequence11n import TESTS, transition


def read(text, meanings, *, positional=False):
    """Keep the names and clause boundaries. Position removes numerical role hints."""
    if not isinstance(text, str) or not text.endswith('.'):
        return None
    state, steps, query = {}, [], None
    for clause in text[:-1].split('. '):
        parts = clause.replace(',', '').split()
        if len(parts) == 3 and parts[1] == 'Stand':
            parts = parts[1:] + parts[:1]
        elif len(parts) == 4 and parts[0] == 'Mindestens':
            parts = parts[2:] + ['mindestens', parts[1]]
        elif len(parts) == 8 and parts[0] == 'Ab' and parts[2] == 'falls' and parts[4] == 'um':
            parts = ['Falls', parts[3], 'ab', parts[1], parts[6], parts[7], 'um', parts[5]]
        if len(parts) == 3 and parts[0] == 'Stand' and parts[2].isdecimal():
            if parts[1] in state:
                return None
            state[parts[1]] = int(parts[2])
        elif (len(parts) == 8 and parts[:4:2] == ['Falls', 'ab'] and parts[6] == 'um'
              and parts[3].isdecimal() and parts[7].isdecimal()):
            sign = meanings.get(parts[4])
            if sign not in (-1, 1):
                return None
            steps.append((parts[1], parts[5], int(parts[3]), sign, int(parts[7])))
        elif (len(parts) == 4 and parts[::2] == ['Ziel', 'mindestens']
              and parts[3].isdecimal() and query is None):
            query = parts[1], int(parts[3])
        else:
            return None
    if (not steps or query is None or query[0] != steps[-1][1] or
            any(a not in state or b not in state for a, b, *_ in steps)):
        return None
    if positional:
        numbers = iter(map(int, re.findall(r'\b\d+\b', text)))
        state = {k: next(numbers) for k in state}
        steps = [(a, b, next(numbers), sign, next(numbers)) for a, b, _, sign, _ in steps]
        query = query[0], next(numbers)
    return state, steps, query[1]


def raw(episode):
    state, steps, goal = episode
    a, b, gate, sign, size = steps[0]
    return state[a], gate, state[b], sign, size, goal


def neural_inputs(pupil, episode):
    """Expose the initial readings, names via shared positions, and each raw action."""
    state, steps, goal = episode
    x = {'bias': 1., 'comparison': 1., 'goal': goal/25}
    for j, (a, b, gate, sign, size) in enumerate(steps):
        for k, n in enumerate((state[a], gate, size, state[b])):
            x[f'number_{4*j+k}'] = n/25
        x[f'meaning_{j}'] = float(sign)
        for k, name in enumerate((a, b)):
            x[f'address_{j}_{k}_{list(state).index(name)}'] = 1.
    signal = x['number_0'], x['number_1'], x['meaning_0'], 1.
    for k, row in enumerate(pupil.projection):
        x[f'core:{k}'] = tanh(sum(a*b for a, b in zip(row, signal, strict=True)))
    p, q = (h.predict(x) for h in pupil.heads)
    return [{**x, 'peer': 2*q-1}, {**x, 'peer': 2*p-1}]


# Open considers how to address, read and populate a transient store.
# A common lookup for both arguments precedes asymmetric exceptions on ties.
POLICIES = [('none', 'both', 'value')] + [
    (key, reads, store)
    for reads in ('both', 'left', 'right')
    for store in ('value', 'change', 'trigger')
    for key in ('last', 'left', 'right')
]


def execute(model, episode, route, drop=None):
    state, steps, goal = episode
    address, reads, store = POLICIES[route]
    memory = {}
    for j, (a, b, threshold, sign, size) in enumerate(steps):
        left = memory.get(None if address == 'last' else a, state[a]) if reads != 'right' else state[a]
        right = memory.get(None if address == 'last' else b, state[b]) if reads != 'left' else state[b]
        value, guard = model.step((left, threshold, right, sign, size, goal), drop=drop)
        if not j:
            first = guard
        if address != 'none':
            key = None if address == 'last' else a if address == 'left' else b
            memory[key] = {'value': value, 'change': value-right, 'trigger': guard}[store]
    return int(value >= goal), first


class Routes:
    def __init__(self, flat=False):
        self.model = Induction()
        self.flat = flat
        self.scores = [0]*len(POLICIES)
        self.checks = self.multi = 0

    @property
    def leaders(self):
        return [i for i, score in enumerate(self.scores) if score == max(self.scores)]

    def observe(self, episode, labels):
        # The local program has already been fitted. No panel answer enters here.
        self.checks += 1
        if len(episode[1]) == 1:
            win = int(execute(self.model, episode, 0) == labels)
            self.scores = [s+win for s in self.scores]
        else:
            self.multi += 1
            for i in range(len(self.scores)):
                self.scores[i] += execute(self.model, episode, i) == labels

    def predict(self, episode, *, cut=False, drop=None):
        return execute(self.model, episode, 0 if cut else self.leaders[0], drop)

    def state(self):
        return dict(model=self.model.state(), flat=self.flat, scores=self.scores[:],
                    checks=self.checks, multi=self.multi)

    @classmethod
    def restore(cls, state):
        result = cls(state['flat'])
        result.model = Induction.restore(state['model'])
        result.scores = state['scores'][:]
        result.checks, result.multi = state['checks'], state['multi']
        return result


def fixed(dynamics, episode):
    """PT11N term library and comparisons, with host-supplied named storage.

    Only claim a numerical state when all surviving transitions agree.
    """
    if not dynamics.enabled:
        return None
    initial, steps, goal = episode
    votes = set()
    for guard in dynamics.guards:
        for i, cells in enumerate(dynamics.options):
            if not all(cells):
                continue
            values = initial.copy()
            for j, (a, b, threshold, sign, size) in enumerate(steps):
                bit = int(TESTS[guard](values[a], threshold))
                if not j:
                    first = bit
                outputs = {transition(p, values[b], size, sign) for p in cells[bit]}
                if len(outputs) != 1:
                    return None
                values[b] = outputs.pop()
            votes.add((int(TESTS[i](values[b], goal)), first))
    return votes.pop() if len(votes) == 1 else None
