"""BC counterfactual and online tests. Only observed closure feeds back to the learner."""
from functools import lru_cache
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

from study11bc import OUT, ROOT, parent
from vibeweights.outcomes11bl import OutcomePolicy
from vibeweights.questions11bc import Frame, candidates, decide, read_policy, select

ARMS = ('bc','closure','first','second','random','empty','cumulative','discount','inverted')
FAMILIES = ('fahrt','versand')


def pair(family, value):
    if family == 'fahrt':
        return (Frame('fahrt', {'zeit': value}),
                ({'halt': 0, 'tempo': 2}, {'halt': 'nie', 'tempo': 0}))
    if family == 'versand':
        return (Frame('versand', {'warenwert': value}),
                ({'freigrenze': value + 1, 'porto': 0}, {'freigrenze': value, 'porto': 5}))
    raise ValueError(family)


def probe(family, value, reader, weights):
    shown, hidden = pair(family, value)
    choices = candidates(shown.completions(reader))
    keys = ('halt','tempo') if family == 'fahrt' else ('porto','freigrenze')
    if set(choices) != set(keys):
        raise AssertionError('Actions')
    outcomes = []
    for case, truth in enumerate(hidden):
        closed = {}
        for j, k in enumerate(keys):
            # In the first world the first key forces zero, and vice versa.
            # An unhelpful field admits both zero and a positive result.
            partial = shown.updated(k, truth[k])
            response = decide(partial, reader, weights, allow_question=False)
            closed[k] = response['kind'] == 'result'
            if closed[k] != (j == case) or (closed[k] and (type(response['value']) not in (int,float)
                    or response['value'] != 0)):
                raise AssertionError('Counterfactual mismatch')
            if not closed[k]:
                missing = decide(partial, reader, weights)
                if missing.get('field') != keys[1-j]:
                    raise AssertionError('Remaining gap')
        outcomes.append(closed)
    return choices, outcomes


def reboot(states):
    # No BB, evaluation code, cases or update history in the new interpreter.
    code = """import sys,json
sys.path.insert(0,'.')
from outcomes11bl import OutcomePolicy
import random
policies = [OutcomePolicy.restore(s) for s in json.load(sys.stdin)]
choices = [[p.choose(k,random.Random(1)) for k in sorted(p.counts)] for p in policies]
print(json.dumps([[p.export() for p in policies], choices]))"""
    with tempfile.TemporaryDirectory() as td:
        (Path(td)/'outcomes11bl.py').write_bytes((ROOT/'src/vibeweights/outcomes11bl.py').read_bytes())
        proc = subprocess.run([sys.executable,'-I','-S','-B','-c',code], cwd=td,
                              input=json.dumps(states), text=True, capture_output=True,
                              check=True, timeout=15)
    restored, actual = json.loads(proc.stdout)
    expected = [[p.choose(k,random.Random(1)) for k in sorted(p.counts)]
                for p in map(OutcomePolicy.restore, states)]
    if actual != expected:
        raise AssertionError('Change of next question across restart')
    return restored


def run():
    t = time.process_time()
    _, lesson, anchor = parent()
    weights = read_policy(OUT/'policy.json',anchor)

    @lru_cache(None)
    def table(family, x):
        return probe(family, x, lesson['reader'], weights)

    totals = {}
    for family in FAMILIES:
        keys = ('halt','tempo') if family == 'fahrt' else ('porto','freigrenze')
        values = range(1,21) if family == 'fahrt' else range(1,99)
        count = len(values)
        wins = dict(bc=0, closure=0)
        for x in values:
            options, pair_results = table(family, x)
            for name in wins:
                choice = select(options, weights, 'learned' if name == 'bc' else name)
                wins[name] += sum(r[choice] for r in pair_results)
        if set(wins.values()) != {count}:
            raise AssertionError('Invisible information')
        totals[family] = dict(paired=2*count, closed=wins, runs=[])
        for seed in range(16):
            stream = random.Random(73100+seed)
            learners = {name: OutcomePolicy(1. if name == 'cumulative' else .85)
                        for name in ('empty','cumulative','discount','inverted')}
            rngs = {k: random.Random(60030 + seed) for k in ARMS}
            score = {k:[0,0] for k in ARMS}
            for phase in range(2):
                if phase:
                    payload = [obj.export() for obj in learners.values()]
                    restored = reboot(payload)
                    if json.loads(json.dumps(payload)) != restored:
                        raise AssertionError('Restart changed policy')
                    learners = {name: OutcomePolicy.restore(obj)
                                for name, obj in zip(learners, restored, strict=True)}
                for _ in range(64):
                    x = stream.choice(values[phase::2])
                    options, outcomes = table(family, x)
                    world = (phase ^ (seed % 2)) ^ int(stream.random() >= .8)
                    for name in ARMS:
                        if name in learners:
                            field = learners[name].choose(options, rngs[name])
                        elif name in ('first','second'):
                            field = keys[int(name == 'second')]
                        else:
                            field = select(options, weights, 'learned' if name == 'bc' else name,
                                           rng=rngs[name])
                        closed = outcomes[world][field]
                        if name in learners and name != 'empty':
                            learners[name].observe(options, field, not closed if name=='inverted' else closed)
                        score[name][phase] += int(closed)
            totals[family]['runs'].append(score)
        sums = {name:[sum(r[name][phase] for r in totals[family]['runs']) for phase in range(2)]
                for name in ARMS}
        best = max(sum(sums[name]) for name in ('bc','first','second','closure','random'))
        totals[family].update(sums=sums, criterion=(sum(sums['discount'])-best >= .10*2048 and
                                                  sums['discount'][1] > sums['cumulative'][1]))
    elapsed = time.process_time()-t
    if elapsed > 90:
        raise RuntimeError('CPU budget')
    return dict(results=totals, trials_per_family=2048, updates_per_run=128,
                distinct_prompts=table.cache_info().currsize, cpu_parent_s=round(elapsed,4),
                restarts=32, release=False)


if __name__ == '__main__':
    print(json.dumps(run(), allow_nan=False))
