"""Exploratory question-policy comparison; the output selector stays fixed."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np
import study_paths as study
from vibeweights import paths12 as p, growth12 as g

ROOT = Path(__file__).resolve().parent


class Probe(p.Paths):
    def __init__(self, *args, question_policy='normal', **kwargs):
        super().__init__(*args, **kwargs)
        if question_policy not in ('normal', 'winner', 'confidence', 'local'):
            raise ValueError('unknown question policy')
        self.question_policy = question_policy

    def issue(self):
        state, live = self._compute()
        if self.question_policy == 'normal' or state.count < 6 or not state.heads:
            return super().issue()
        used = {j for j, _, _ in self._events}
        free = [j for j in range(len(self.keys)) if j not in used]
        if not free or len(live) < 2:
            return None
        if self.question_policy == 'winner':
            route = state.winner
        elif self.question_policy == 'confidence':
            route = max(range(len(state.heads)), key=lambda i: state.features[i][5])
        else:
            route = 0
        scores = self._scores[route, live]
        mass = np.exp2(scores - scores.max())
        mass /= mass.sum()
        imbalance = abs(np.einsum('i,ij->j', mass, self._votes[np.ix_(live, free)]))
        if min(imbalance) >= 1 - 1e-12:
            return None
        j = free[int(np.argmin(np.round(imbalance, 9)))]
        self._events.append((j, None, 0))
        return self._ticket(j), self.keys[j]


def course(tr, extra, lines, judge, params, policy):
    obj = Probe(tr, extra, lines, params, question_policy=policy)
    asked, decisions = [], []
    for _ in range(12):
        pair = obj.issue()
        if pair:
            token, x = pair
            if x not in tr + extra or x in asked:
                raise ValueError('invalid question')
            asked.append(x)
            obj.reply(token, judge(x))
        decisions.append(obj.decision())
    return decisions, asked


def measure(name, params):
    pairs = list(study.tasks(name))
    policies = ('normal', 'winner', 'confidence', 'local')
    cells, trials = {}, {mode: [] for mode in policies}
    for tr, extra, lines, judge, exam in pairs:
        control, questions = study.course(tr, extra, lines, judge, params)
        for mode in policies:
            states, asked = course(tr, extra, lines, judge, params, mode)
            if asked[:6] != questions[:6]:
                raise ValueError('warm-up changed')
            if mode == 'normal' and (asked != questions or states != control):
                raise ValueError('normal diverged from parallel')
            ids = []
            for state in states:
                ident = g.digest(state.head)
                cells[ident] = state.head
                ids.append(ident)
            trials[mode].append((ids, asked, questions))
    exam = pairs[0][4]
    if any(row[4] != exam for row in pairs):
        raise ValueError('exam differs across tasks')
    cold = study.old.s.evaluate_later(cells, exam)
    result = {}
    for mode, group in trials.items():
        totals = Counter()
        per_task = []
        for i, (ids, asked, control) in enumerate(group):
            truth = [pairs[i][3](x) for x in exam]
            scores = [sum(a == b for a, b in zip(cold[ident], truth, strict=True)) for ident in ids]
            totals['right8'] += scores[7]
            totals['right12'] += scores[11]
            totals['changed8'] += asked[:8] != control[:8]
            totals['changed12'] += asked[:12] != control[:12]
            per_task.append(dict(right8=scores[7], right12=scores[11], questions=asked))
        result[mode] = dict(totals, tasks=per_task)
    print(name, {k: {x:v for x,v in row.items() if x != 'tasks'} for k,row in result.items()}, flush=True)
    return result


def main(names):
    selectors = json.loads((ROOT / 'selector.json').read_bytes())
    result = {name: measure(name, selectors[name]['long']) for name in names}
    study.old.save(ROOT / 'probes.json', result)


if __name__ == '__main__':
    main(sys.argv[1:])
