#!/usr/bin/env python3
"""Run the deterministic PT10J readiness diagnostic."""
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'src'))
from vibeweights.readiness10 import (Evidence, HYPOTHESES, Invalid, TOKENS,
                                     answer, apply, parse_story)

def make_demo(mapping, token, a='Anna', b='Berta', c='Clara'):
    before = {a: 4, b: 5, c: 6}
    after = apply(before, (a, token, b), mapping)
    fmt = lambda d, order: ', '.join(f'{n} {d[n]}' for n in order)
    return f'Vorher: {fmt(before, (a,b,c))}. Ereignis: {a} {token} {b}. Nachher: {fmt(after, (c,a,b))}.'

def stories():
    """Fixed paired inputs, shared across all worlds, distinct from teaching names."""
    rng = random.Random(101011)
    names = ('Dora', 'Emil', 'Frieda')
    for _ in range(32):
        order = list(names)
        rng.shuffle(order)
        start = ', '.join(f'{n} {rng.randrange(6, 10)}' for n in order)
        events = []
        for __ in range(4):
            a, b = rng.sample(names, 2)
            events.append(f'{a} {rng.choice(TOKENS)} {b}')
        q = rng.choice(names)
        a, b = rng.sample(names, 2)
        yield f"Am Anfang: {start}. {'. '.join(events)}. Wie viele Kugeln hat {q}? Hat {a} mehr Kugeln als {b}?"

def reference_answer(story, mapping):
    # Separate state-update formulation from the learner's apply() path.
    initial, events, q, a, b = parse_story(story)
    state = dict(initial)
    for actor, token, target in events:
        role = mapping[token]
        state[actor] += 1 if role == 'plus' else -1
        if role == 'transfer':
            state[target] += 1
        if min(state.values()) < 0:
            raise Invalid('insufficient quantity')
    return state[q], state[a] > state[b]

def trial():
    results = {k: {'correct': 0, 'incorrect': 0, 'abstain': 0} for k in ('no_teaching','taught','reloaded','withdrawn','retaught')}
    trace = None
    controls = {name: {'passed': 0, 'failed': 0} for name in ('malformed', 'inconsistent', 'insufficient', 'mixed_worlds', 'stale')}
    for index, mapping in enumerate(HYPOTHESES):
        world = f'world-{index}'
        d1, d2 = (make_demo(mapping, t) for t in TOKENS[:2])
        empty = Evidence(world)
        taught = empty.teach(world, 'first', d1).teach(world, 'second', d2)
        loaded = Evidence.loads(taught.dumps(), world, taught.records)
        withdrawn = loaded.withdraw('second')
        retaught = withdrawn.teach(world, 'second', d2)
        conditions = (empty, taught, loaded, withdrawn, retaught)
        checks = (
            lambda: empty.teach(world, 'bad', 'malformed'),
            lambda: taught.teach(world, 'conflict', make_demo(HYPOTHESES[(index + 1) % 6], next(t for t in TOKENS if HYPOTHESES[(index + 1) % 6][t] != mapping[t]))),
            lambda: answer(taught, world, 'Am Anfang: Dora 0, Emil 0, Frieda 0. Dora ' + next(t for t in TOKENS if mapping[t] == 'minus') + ' Emil. Wie viele Kugeln hat Dora? Hat Dora mehr Kugeln als Emil?'),
            lambda: taught.teach('other-world', 'bad', d1),
            lambda: Evidence.loads(taught.dumps(), world, withdrawn.records),
        )
        for name, check in zip(controls, checks):
            try:
                check()
            except Invalid:
                controls[name]['passed'] += 1
            else:
                controls[name]['failed'] += 1
        for story in stories():
            truth = reference_answer(story, mapping)
            for label, evidence in zip(results, conditions):
                got = answer(evidence, world, story)
                for actual, expected in zip(got, truth):
                    results[label]['abstain' if actual is None else 'correct' if actual == expected else 'incorrect'] += 1
            if trace is None:
                trace = {'world': world, 'mapping': mapping, 'demonstrations': [d1,d2], 'story': story, 'expected': truth, 'after_teaching': answer(taught, world, story)}
    return {'diagnostic': 'PT10J readiness probe, not PT11 admission', 'worlds': 6, 'stories_per_world': 32, 'questions_per_story': 2, 'conditions': results, 'negative_controls': controls, 'failure_handling': 'Invalid input raises Invalid; ambiguous answers abstain independently; unexpected errors stop the trial.', 'trace': trace}

if __name__ == '__main__':
    print(json.dumps(trial(), sort_keys=True, separators=(',', ':')))
