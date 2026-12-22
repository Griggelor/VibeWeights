"""Bottom-up induction from binary observations, without state-value labels.

The sixth column is a comparison threshold, never an expression operand.
Search stops when both branches fit or when another generation cannot improve;
the beam limits work per generation, not expression depth or archive lifetime.
"""
from copy import deepcopy
from math import isfinite


class Induction:
    def __init__(self):
        self.model = None

    def fit(self, rows, *, flat=False):
        rows = list(rows)
        if not rows:
            raise ValueError('at least one observation is required')
        for x, y, b in rows:
            if (len(x) != 6 or any(not isinstance(v, (int, float)) or not isfinite(v) for v in x)
                    or y not in (0, 1) or b not in (0, 1)):
                raise ValueError('expected six finite inputs and two binary labels')
        xs = [tuple(x) for x, _, _ in rows]
        ys = [int(y) for _, y, _ in rows]
        bs = [int(b) for _, _, b in rows]
        # Every raw feature pair and both directions, including equality cases.
        guards = []
        for a in range(5):
            for b in range(5):
                if a != b:
                    for op in ('>=', '>'):
                        err = sum(((x[a] >= x[b]) if op == '>=' else (x[a] > x[b])) != label
                                  for x, label in zip(xs, bs))
                        guards.append((err, a, b, op))
        ge, ga, gb, go = min(guards)
        nodes, columns = [], []
        trials = 0
        def add(op, a, b, values):
            nonlocal trials
            trials += 1
            errors = [sum((v >= x[5]) != y for x, y, branch, v in zip(xs, ys, bs, values)
                          if branch == k) for k in (0, 1)]
            node = {'op': op, 'a': a, 'b': b, 'errors': errors}
            nodes.append(node)
            columns.append(values)
            return len(nodes) - 1
        for i in range(5):
            add('input', i, None, [x[i] for x in xs])
        best = [min(range(5), key=lambda i: nodes[i]['errors'][k]) for k in (0, 1)]
        frontier = list(range(5))
        generation = 0
        seen = set()
        while frontier:
            generation += 1
            before = [nodes[i]['errors'][k] for k, i in enumerate(best)]
            new = []
            # Extend each previous-generation expression by any raw input.
            # Thus all one- and two-operation expressions are explored, including
            # products with individually poor predictive error.
            for a in frontier:
                for b in range(5):
                    for op, reverse in (('+', False), ('-', False), ('-', True), ('*', False)):
                        aa, bb = (b, a) if reverse else (a, b)
                        if op in ('+', '*') and aa > bb:
                            aa, bb = bb, aa
                        key = (op, aa, bb)
                        if key in seen:
                            continue
                        seen.add(key)
                        av, bv = columns[aa], columns[bb]
                        if op == '+':
                            values = [u + v for u, v in zip(av, bv)]
                        elif op == '-':
                            values = [u - v for u, v in zip(av, bv)]
                        else:
                            values = [u * v for u, v in zip(av, bv)]
                        if not all(isfinite(v) for v in values):
                            continue
                        idx = add(op, aa, bb, values)
                        new.append(idx)
                        for k in (0, 1):
                            if nodes[idx]['errors'][k] < nodes[best[k]]['errors'][k]:
                                best[k] = idx
            if flat or all(nodes[i]['errors'][k] == 0 for k, i in enumerate(best)):
                break
            after = [nodes[i]['errors'][k] for k, i in enumerate(best)]
            if generation >= 2 and after == before:
                break
            # Preserve the whole first generation: a useful product can have
            # worse solo score than the carry and still be essential later.
            if generation == 1:
                frontier = new
            else:
                frontier = sorted(new, key=lambda i: (min(nodes[i]['errors']),
                                                       sum(nodes[i]['errors']), i))[:64]
        self.model = {'version': 1, 'guard': [ga, gb, go], 'guard_errors': ge,
                      'nodes': nodes, 'effects': best, 'trials': trials,
                      'generations': generation, 'flat': bool(flat),
                      'examples': len(rows), 'branch_counts': [bs.count(0), bs.count(1)]}
        return self

    def step(self, x, drop=None):
        if self.model is None:
            return None
        if len(x) != 6 or any(not isinstance(v, (int, float)) or not isfinite(v) for v in x):
            raise ValueError('expected six finite inputs')
        a, b, op = self.model['guard']
        trigger = int(x[a] >= x[b] if op == '>=' else x[a] > x[b])
        nodes = self.model['nodes']
        def value(i):
            if i == drop:
                return 0
            n = nodes[i]
            if n['op'] == 'input':
                return x[n['a']]
            u, v = value(n['a']), value(n['b'])
            return u + v if n['op'] == '+' else u - v if n['op'] == '-' else u * v
        return value(self.model['effects'][trigger]), trigger

    def parents(self):
        if self.model is None:
            return []
        nodes, found = self.model['nodes'], set()
        def visit(i):
            n = nodes[i]
            if n['op'] == 'input':
                return
            if i in found:
                return
            found.add(i)
            visit(n['a'])
            visit(n['b'])
        for effect in self.model['effects']:
            n = nodes[effect]
            if n['op'] != 'input':
                visit(n['a'])
                visit(n['b'])
        return sorted(found)

    def state(self):
        return deepcopy(self.model) if self.model is not None else {'version': 1, 'trials': 0, 'unfit': True}

    @classmethod
    def restore(cls, state):
        obj = cls()
        if not state.get('unfit'):
            obj.model = deepcopy(state)
        return obj

    def details(self):
        if self.model is None:
            return None
        nodes = self.model['nodes']
        def expr(i):
            n = nodes[i]
            if n['op'] == 'input':
                return 'input' + str(n['a'])
            return '(' + expr(n['a']) + ' ' + n['op'] + ' ' + expr(n['b']) + ')'
        a, b, op = self.model['guard']
        return {'guard': f'input{a} {op} input{b}', 'guard_errors': self.model['guard_errors'],
                'effects': [expr(i) for i in self.model['effects']],
                'effect_errors': [nodes[i]['errors'][k] for k, i in enumerate(self.model['effects'])],
                'carry_errors': nodes[2]['errors'][:],
                'parents': [{'id': i, 'expression': expr(i), 'solo_errors': nodes[i]['errors'][:]}
                            for i in self.parents()],
                'trials': self.model['trials'], 'generations': self.model['generations'],
                'flat': self.model['flat'], 'branch_counts': self.model['branch_counts'][:]}
