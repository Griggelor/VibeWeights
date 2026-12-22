"""Mixed meanings, exceptions, changes, and held-out relations in one stream."""
import re
from time import perf_counter
import numpy as np
from lineage11ab import main, protected, digest, compare, require, memory_kib
from vibeweights.scope11ab import Student

CONTEXTS = ('Werkstatt', 'Garten', 'Küche', 'Atelier', 'Keller', 'Büro')
WORDS = ('halte', 'spiegele', 'wende', 'begrenze', 'drehe', 'sichere')
FORMS = ('{c}. Bitte {v}.', 'Bitte {v}. Ort: {c}.')
TEST_FORM = 'Für {c}: bitte {v}.'
ARMS = ('shared', 'local', 'adaptive')


def parse(text):
    tokens = re.findall(r'[a-zäöüß]+', text.lower())
    cs = [i for i, w in enumerate(CONTEXTS) if w.lower() in tokens]
    vs = [i for i, w in enumerate(WORDS) if w in tokens]
    require(len(cs) == len(vs) == 1, 'unknown or ambiguous sentence')
    return cs[0], vs[0]


def materials(seed, family):
    rng = np.random.default_rng([seed, 11689, family])
    rc, rv = rng.integers(0, 2, (2, 6))
    if family == 0:
        relation = rc[:, None] ^ rv[None, :]
    elif family == 1:
        relation = (rc[:, None] | rv[None, :]).astype(int)
    else:
        relation = rng.integers(0, 2, (6, 6))
    # Structured and arbitrary rows occur together, with explicit exceptions.
    if family != 2:
        relation[3:] = rng.integers(0, 2, (3, 6))
    exception = np.zeros((6, 6), bool)
    for c in range(3):
        exception[c, int(rng.integers(6))] = True
    relation = relation ^ exception
    changed = np.zeros((6, 6), bool)
    for c in range(6):
        changed[c, int(rng.integers(6))] = True
    # Different omitted subsets each phase, preserving observations of all words.
    omissions = [rng.permutation(6) for _ in range(3)]
    return relation, exception, changed, omissions


def lesson_stream(seed, family):
    relation, exception, changed, omissions = materials(seed, family)
    rng = np.random.default_rng([seed, 11690, family])
    phases = []
    for phase in range(3):
        law = relation ^ (changed if phase >= 1 else False)
        pairs = [(c, v) for c in range(6) for v in range(6) if v != omissions[phase][c]]
        events = []
        for iteration in range(24):
            for i in rng.permutation(len(pairs)):
                c, v = pairs[i]
                x = int(rng.integers(2))
                # Sometimes both candidate predictions coincide and reveal nothing.
                predictions = [x, x ^ int(rng.random() < .75)]
                text = FORMS[iteration % 2].format(c=CONTEXTS[c], v=WORDS[v])
                events.append((text, predictions, predictions[int(law[c, v])]))
        phases.append(events)
    return phases


def teach(seed, phases, stop=None, state=None, start=0, omit=None):
    learner = Student([seed, 11691], state)
    for phase in range(start, len(phases) if stop is None else stop):
        for i, (text, predictions, outcome) in enumerate(phases[phase]):
            if (phase, i) == omit:
                continue
            c, v = parse(text)
            learner.observe(c, v, predictions, outcome)
    return learner


def examine(student, relation, exception, changed, omissions, phase):
    law = relation ^ (changed if phase >= 1 else False)
    buckets = {a: {b: dict(correct=0, wrong=0, abstain=0) for b in
                  ('all', 'first_rows', 'last_rows', 'exception', 'changed', 'stable', 'heldout', 'seen', 'newly_heldout')} for a in ARMS}
    for c in range(6):
        for v in range(6):
            ids = parse(TEST_FORM.format(c=CONTEXTS[c], v=WORDS[v]))
            values = student.probabilities(*ids)
            held = v == omissions[phase][c]
            # Current exclusion may have been observed in a previous phase.
            groups = ['all', 'first_rows' if c < 3 else 'last_rows', 'exception' if exception[c, v] else None,
                      'changed' if changed[c, v] else 'stable', 'heldout' if held else 'seen',
                      'newly_heldout' if held and student.mass[c, v] == 0 else None]
            for name, p in zip(ARMS, values):
                choice = None if abs(p-.5) < .1 else int(p >= .5)
                result = 'abstain' if choice is None else ('correct' if choice == law[c, v] else 'wrong')
                for g in groups:
                    if g is not None:
                        buckets[name][g][result] += 1
    return buckets


def experiment(seed, family):
    relation, exception, changed, omissions = materials(seed, family)
    phases = lesson_stream(seed, family)
    learner = Student([seed, 11691])
    scores = []
    for phase in range(3):
        learner = teach(seed, phases, start=phase, stop=phase+1, state=learner.state())
        scores.append(examine(learner, relation, exception, changed, omissions, phase))
    require(learner.state() == teach(seed, phases).state(), 'restart drift')
    # Withdraw an early observation and replay from the immediately preceding clean prefix.
    removed = (0, 0)
    clean = teach(seed, phases, omit=removed)
    first = teach(seed, phases, stop=1, omit=removed)
    resumed = teach(seed, phases, start=1, state=first.state())
    require(clean.state() == resumed.state(), 'withdrawal drift')
    return dict(scores=scores, state=digest(learner.state()), withdrawn=digest(clean.state()),
                answers=sum(map(len, phases)), omissions=[x.tolist() for x in omissions],
                exceptions=int(exception.sum()), changes=int(changed.sum()))


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (_, _, _, _, proof):
        arms = {name: experiment(seed, i) for i, name in enumerate(('xor_mixed', 'or_mixed', 'random'))}
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, arms=arms, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{family}/adaptive-{other}/{group}/{metric}': compare(rows, lambda r:
            sum((1 if metric == 'correct' else -1) *
                (p['adaptive'][group][metric]-p[other][group][metric])
                for p in r['arms'][family]['scores']))
            for family in ('xor_mixed', 'or_mixed', 'random') for other in ('shared', 'local')
            for group in ('all', 'heldout', 'exception', 'changed') for metric in ('correct', 'wrong', 'abstain')}


if __name__ == '__main__':
    main(run, contrasts)
