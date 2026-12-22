"""Private alternatives to PT11O local expressions and memory access patterns."""
from functools import partial
from operator import add, mul, sub
import re

from .routes11o import POLICIES, execute, raw, read
from .school10 import require

OPS = {'+': add, '-': sub, '*': mul}


def parse(text, meanings):
    """Provide one further surface permutation. No inferred meaning for missing words."""
    pattern = r'(\w+) (\w+) um (\d+), sobald (\w+) mindestens (\d+) hat\.'
    standard = re.sub(pattern, r'Falls \4 ab \5, \1 \2 um \3.', text)
    return read(standard, meanings)


def history(model, episode, lags):
    """Read the k-th previous local write independently at each argument."""
    state, steps, goal = episode
    values = {k: [] for k in state}
    def at(name, lag):
        seq = values[name]
        return seq[-lag] if lag <= len(seq) else state[name]
    for j, (a, b, gate, sign, size) in enumerate(steps):
        vector = at(a, lags[0]), gate, at(b, lags[1]), sign, size, goal
        output, bit = model.step(vector)
        if not j:
            first = bit
        values[b].append(output)
    return int(output >= goal), first


def operand(nodes, i, x):
    node = nodes[i]
    if node['op'] == 'input':
        return x[node['a']]
    return OPS[node['op']](operand(nodes, node['a'], x), operand(nodes, node['b'], x))


class Composite:
    def __init__(self, nodes, spec):
        self.nodes = nodes
        self.i, self.operation, self.j, self.inclusive = spec

    def step(self, x, drop=None):
        hit = x[0] >= x[1] if self.inclusive else x[0] > x[1]
        if not hit:
            return x[2], 0
        delta = OPS[self.operation](operand(self.nodes, self.i, x), operand(self.nodes, self.j, x))
        return x[2]+delta, 1


def reopened(parent, singles, beam=3, depth=1, force=False):
    """Connect two archived subtrees. Restrict generation effort, keep the full archive."""
    rows = [(raw(ep), labels) for ep, labels in singles]
    mismatches = sum(execute(parent, ep, 0) != labels for ep, labels in singles)
    if not mismatches and not force:
        return [], 0, 0
    nodes = parent.model['nodes']
    levels = []
    for node in nodes:
        levels.append(0 if node['op'] == 'input' else 1+max(levels[node['a']], levels[node['b']]))
    ids = [i for i, d in enumerate(levels) if d <= depth]
    inclusive = min((True, False), key=lambda ge: sum(
        int(x[0] >= x[1] if ge else x[0] > x[1]) != labels[1] for x, labels in rows))
    positive = [(x, y[0]) for x, y in rows if (x[0] >= x[1] if inclusive else x[0] > x[1])]
    cols = {i: [operand(nodes, i, x) for x, _ in positive] for i in ids}
    candidates = []
    for i in ids:
        for j in ids:
            for op, fn in OPS.items():
                if i > j and op != '-':
                    continue
                mistakes = sum((x[2]+fn(a, b) >= x[5]) != y
                               for (x, y), a, b in zip(positive, cols[i], cols[j]))
                candidates.append((mistakes, levels[i]+levels[j], i, op, j))
    # Keep several explanations even if the first one fits every confirmed bit.
    candidates.sort()
    specs = [[i, op, j, inclusive] for _, _, i, op, j in candidates[:beam]]
    return specs, len(candidates), mismatches


class Worlds:
    def __init__(self, parent, lessons, *, depth=3, beam=3, force=False):
        require(len(lessons) >= 32 and all(len(x[1]) == 1 for x, _ in lessons[:32]),
                'missing single-step evidence')
        self.specs, self.trials, self.errors = reopened(parent, lessons[:32], beam, force=force)
        self.models = [parent] + [Composite(parent.model['nodes'], spec) for spec in self.specs]
        self.paths = list(range(len(POLICIES))) + [
            (i, j) for i in range(1, depth+1) for j in range(1, depth+1) if (i, j) != (1, 1)]
        self.keys = [(i, p) for i in range(len(self.models)) for p in range(len(self.paths))]
        self.start = [0]*len(self.keys)
        for ep, labels in lessons:
            self.update(self.start, ep, labels)

    def simulate(self, candidate, ep):
        m, p = self.keys[candidate]
        path = self.paths[p]
        if isinstance(path, int):
            return execute(self.models[m], ep, path)
        return history(self.models[m], ep, path)

    def update(self, scores, ep, labels):
        if len(ep[1]) == 1:
            wins = [int(execute(model, ep, 0) == labels) for model in self.models]
            for i, (m, _) in enumerate(self.keys):
                scores[i] += wins[m]
        else:
            for i in range(len(self.keys)):
                scores[i] += int(self.simulate(i, ep) == labels)

    def best(self, scores, *, old_access=False, old_effect=False):
        eligible = [i for i, (m, p) in enumerate(self.keys)
                    if (not old_effect or m == 0) and (not old_access or p < len(POLICIES))]
        return max(eligible, key=scores.__getitem__)

    def voters(self, scores, rng, width=12):
        top = max(scores)
        pool = [i for i, score in enumerate(scores) if score == top]
        rng.shuffle(pool)
        return [partial(self.simulate, pool[j % len(pool)]) for j in range(width)]
