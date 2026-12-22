"""PT11AC: controlled relational facts and host-supplied two-step traversal.

Sentences are templates parsed into fixed IDs, not free language. The binary
side cue is deliberately correlated with the parity of the answer and is an
artificial shortcut, not an independent natural-language observation.
"""
import re
from time import perf_counter
import numpy as np
from vibeweights.semester11ac import Student

ENTITIES = ('Alma', 'Bela', 'Cora', 'Dino', 'Elia', 'Fero', 'Gina', 'Hugo')
RELATIONS = ('arbeitet', 'liegt', 'liefert')
FORMS = ('{s} {r}; Hinweis {cue}.', 'Hinweis {cue}: {s} {r}.')
TEST_FORM = 'Für {s} gilt {r}, Hinweis {cue}.'
CHECKPOINTS = (0, 64, 128, 192, 256, 320, 384)
ARMS = ('shared', 'local')


def parse(text):
    words = re.findall(r'[a-zäöüß]+', text.lower())
    ss = [i for i, x in enumerate(ENTITIES) if x.lower() in words]
    rr = [i for i, x in enumerate(RELATIONS) if x in words]
    cc = [i for i, x in enumerate(('hell', 'dunkel')) if x in words]
    if len(ss) != 1 or len(rr) != 1 or len(cc) != 1:
        raise ValueError('unknown or ambiguous template')
    return rr[0], ss[0], cc[0]


def sentence(form, r, s, cue):
    return form.format(s=ENTITIES[s], r=RELATIONS[r], cue=('hell', 'dunkel')[cue])


def materials(seed, random_world):
    rng = np.random.default_rng([seed, 11643, int(random_world)])
    if random_world:
        before = rng.integers(0, 6, size=(3, 8))
    else:
        before = np.fromfunction(lambda r, s: (s + 2*r + 1) % 6, (3, 8), dtype=int).astype(int)
    # The reserved topic has its own subjects and objects, with no training edges.
    if random_world:
        before[:, 6:] = 6 + rng.integers(0, 2, size=(3, 2))
    else:
        before[:, 6:] = np.fromfunction(lambda r, s: 6 + (r + s) % 2, (3, 2), dtype=int)
    after = before.copy()
    changed = np.zeros((3, 8), dtype=bool)
    # Four of twelve taught facts change at the midpoint.
    for r, s in ((0, 0), (0, 3), (1, 1), (1, 4)):
        after[r, s] = (after[r, s] + 1) % 6
        changed[r, s] = True
    return before, after, changed


def lessons(seed, random_world):
    before, after, _ = materials(seed, random_world)
    rng = np.random.default_rng([seed, 11644, int(random_world)])
    events = []
    for epoch in range(32):
        for k in rng.permutation(12):
            r, s = divmod(int(k), 6)
            target = int((before if epoch < 16 else after)[r, s])
            cue = (target % 2) ^ int(rng.random() < .1)
            text = sentence(FORMS[epoch % 2], r, s, cue)
            events.append((text, target))
    return events


def teach(events, start=0, stop=None, state=None, omit=None):
    student = Student(state)
    for i in range(start, len(events) if stop is None else stop):
        if i != omit:
            text, target = events[i]
            student.observe(*parse(text), target)
    return student


def examine(student, law, changed, cue_broken=False):
    groups = ('known', 'stable', 'changed', 'two_step', 'new_topic', 'new_relation')
    result = {a: {g: dict(correct=0, wrong=0, abstain=0) for g in groups} for a in ARMS}
    def ask(r, s, arm):
        if cue_broken is None:
            return student.predict(r, s, None, arm)
        cue = int(law[r, s]) % 2 ^ int(cue_broken)
        return student.predict(*parse(sentence(TEST_FORM, r, s, cue)), arm)
    def count(arm, group, prediction, answer):
        key = 'abstain' if prediction is None else ('correct' if prediction == answer else 'wrong')
        result[arm][group][key] += 1
    for arm in ARMS:
        for r in range(2):
            for s in range(6):
                pred = ask(r, s, arm)
                count(arm, 'known', pred, int(law[r, s]))
                count(arm, 'changed' if changed[r, s] else 'stable', pred, int(law[r, s]))
        # Both orders are host-supplied methods. No composed answer is taught.
        for first, second in ((0, 1), (1, 0)):
            for s in range(6):
                middle = int(law[first, s])
                expected = int(law[second, middle])
                prediction = ask(first, s, arm)
                if prediction is not None:
                    prediction = ask(second, prediction, arm)
                count(arm, 'two_step', prediction, expected)
        for r in range(2):
            for s in (6, 7):
                count(arm, 'new_topic', ask(r, s, arm), int(law[r, s]))
        for s in range(8):
            count(arm, 'new_relation', ask(2, s, arm), int(law[2, s]))
    return result


def experiment(seed, random_world):
    before, after, changed = materials(seed, random_world)
    events = lessons(seed, random_world)
    student = Student()
    scores = []
    for i, checkpoint in enumerate(CHECKPOINTS):
        if i:
            student = teach(events, CHECKPOINTS[i-1], checkpoint, student.state())
        law = before if checkpoint < 192 else after
        scores.append(dict(lessons=checkpoint, normal=examine(student, law, changed),
                           broken=examine(student, law, changed, True),
                           neutral=examine(student, law, changed, None)))
    continuous = teach(events)
    if student.state() != continuous.state():
        raise AssertionError('restart drift')
    # Withdraw one early confirmed assertion, then replay all later lessons.
    withdrawn = teach(events, omit=0)
    prefix = teach(events, stop=192, omit=0)
    resumed = teach(events, start=192, state=prefix.state())
    if withdrawn.state() != resumed.state():
        raise AssertionError('withdrawal drift')
    from lineage11ac import digest
    return dict(scores=scores, state=digest(student.state()), withdrawn=digest(withdrawn.state()),
                lesson_count=len(events), parameters=sum(x.size for x in (student.pair, student.entity, student.relation, student.cue, student.local)))


def run(seed, folder):
    from lineage11ac import protected, memory_kib
    t = perf_counter()
    with protected(seed, folder) as (_, _, _, _, proof):
        arms = {name: experiment(seed, random_world) for name, random_world in (('structured', False), ('arbitrary', True))}
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, arms=arms, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    from lineage11ac import compare
    return {f'{world}/{group}/{condition}/shared-local': compare(rows, lambda r:
            r['arms'][world]['scores'][-1][condition]['shared'][group]['correct'] -
            r['arms'][world]['scores'][-1][condition]['local'][group]['correct'])
            for world in ('structured', 'arbitrary') for group in ('known', 'changed', 'two_step', 'new_topic', 'new_relation')
            for condition in ('normal', 'broken', 'neutral')}


if __name__ == '__main__':
    from lineage11ac import main
    main(run, contrasts)
