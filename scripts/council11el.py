"""PT11EL. Run with PYTHONPATH=src:scripts python scripts/council11el.py."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __package__:
    from . import contextmore11eh2, reserve11eh3, worlds11eh
else:
    import contextmore11eh2
    import reserve11eh3
    import worlds11eh

from vibeweights.attribute11ea import Open
from vibeweights.experts11el import Council
from vibeweights.reference11dz import Extension
from vibeweights.select11eb import Gate, Selector
from vibeweights.triad11du import Head, parse
from vibeweights.world11eh import Router, School


SCOPE = 'labor'
WORLDS = ('hafen', 'klinik', 'werk')
CUES = ('amber', 'jade', 'ruby')
TERMS = ('cook', 'pilot', 'tailor')
TRAIN = (('mole am abend', 'hafen'), ('neue mole', 'hafen'),
         ('visite am morgen', 'klinik'), ('kurze visite', 'klinik'),
         ('frische gussform', 'werk'), ('gussform am rand', 'werk'))
RESERVE = (('mole im wind', 'hafen'), ('vor der mole', 'hafen'),
           ('visite beginnt', 'klinik'), ('nach der visite', 'klinik'),
           ('alte gussform', 'werk'), ('gussform kuehlt ab', 'werk'),
           ('mole visite', None), ('gussform mole', None),
           ('am montag', None), ('not visite', None))
# Ordered by CUES. No evaluation labels are passed to dispatch.
INITIAL = {'hafen': ('cook', 'pilot', 'tailor'), 'klinik': ('pilot', 'tailor', 'cook'),
           'werk': ('tailor', 'cook', 'pilot')}
UPDATED = dict(INITIAL, werk=('tailor', 'cook', 'cook'))


def model():
    school = School(SCOPE, Router.fit(TRAIN), TERMS, CUES, ('a', 'b'))
    for world in WORLDS:
        for cue, term in zip(CUES, INITIAL[world], strict=True):
            school = school.record(SCOPE, world, 'a', cue, 1, term)
    return Council.from_school(school)


def parent():
    # Fixed positive control as in test_world11eh. No donor or population writes.
    base = Head((('index 0', 1., 0., 0.), ('index 1', 0., 1., 0.)), .25, True)
    roles = Head((('direct post near True', 1., 0., 0.),
                  ('direct post near single', 0., 1., 0.),
                  ('direct pre near True', 0., 1., 0.),
                  ('direct pre near single', 1., 0., 0.)), .25, True)
    ext = Extension(base, roles, (('former', 'latter', 'ordinal'),), 'linked')
    return Selector(Open(ext, parallel=True), Gate((('bias', 1.),)))


def probe(council, gold=INITIAL):
    reader = parent()
    counts = Counter(right=0, wrong=0, missing=0, unsupported=0, abstained=0, calls=0)
    traces, owners = [], Counter()
    for context, world in RESERVE:
        for index, cue in enumerate(CUES):
            target = gold[world][index] if world else None
            for x, y in permutations(TERMS, 2):
                prefix = f'With Emil as the {x} and Lara as the {y} '
                person = {x: 'Emil', y: 'Lara'}.get(target)
                for reverse, tail in enumerate((f'Omar greets the {cue}', f'the {cue} greets Omar')):
                    frame = parse(prefix+tail, ('Emil', 'Lara', 'Omar'))
                    result = council.infer(reader, SCOPE, context, frame)
                    if result.world != world:
                        raise ArithmeticError('positive router control failed')
                    counts['calls'] += result.calls
                    if result.expert is not None:
                        owners[world+'->'+result.expert] += 1
                    traces.append((result.world, result.expert, result.answer, result.reason))
                    if person is None:
                        key = 'unsupported' if result.answer else 'abstained'
                    else:
                        event = ('Omar', 'greets', person)
                        expected = event[::-1] if reverse else event
                        key = 'right' if result.answer == expected else 'wrong' if result.answer else 'missing'
                    counts[key] += 1
    pin = sha256(json.dumps(traces, separators=(',', ':')).encode()).hexdigest()
    return dict(counts, owners=dict(owners), requests=len(traces), trace=pin,
                weights_bytes=sum(len(m.data) for _, m in council.heads))


def damage(c):
    for world in WORLDS[:2]:
        c = c.record(SCOPE, world, 'a', 'amber', 2, 'tailor')
        c = c.record(SCOPE, world, 'b', 'jade', 1, 'cook')
    return c.record(SCOPE, 'werk', 'a', 'ruby', 2, 'cook')


def correct(c):
    for world, term in (('hafen', 'cook'), ('klinik', 'pilot')):
        c = c.record(SCOPE, world, 'a', 'amber', 3, term)
        c = c.record(SCOPE, world, 'b', 'jade', 2, None)
    return c


def restart(c, mode):
    raw = c.pack()
    with TemporaryDirectory() as root:
        path = Path(root)/'snapshot'
        path.write_bytes(raw)
        output = subprocess.check_output([sys.executable, str(Path(__file__).resolve()),
                                          mode, str(path), sha256(raw).hexdigest()])
    return json.loads(output)


def resume(mode, path, digest):
    c = Council.unpack(Path(path).read_bytes(), digest)
    if mode == 'repair':
        c = correct(c)
    elif mode != 'read':
        raise ValueError('unknown replay mode')
    return dict(score=probe(c, UPDATED), digest=sha256(c.pack()).hexdigest())


def historical():
    """Unchanged EH training. Oracle supplies only a known setting, never a role."""
    data = worlds11eh
    labels = ('stage', 'club')
    router = Router.fit((t, w) for w, group in zip(labels, data.TRAIN, strict=True) for t in group)
    s = School(SCOPE, router, data.TERMS, data.CUES, ('a',))
    for world, bindings in zip(labels, data.BINDINGS, strict=True):
        for cue, term in bindings.items():
            s = s.record(SCOPE, world, 'a', cue, 1, term)
    c = Council.from_school(s)
    missing = c.remove('stage')
    renewed = missing.record(SCOPE, 'stage', 'a', 'bravery', 2, None)
    renewed = renewed.record(SCOPE, 'stage', 'a', 'bravery', 3, 'manager').install('stage')
    arms = dict(full=c, empty=Council(s), absent=missing, renewed=renewed,
                swapped=c.swap_for_control(*labels))
    known = {'stage': 'rehearsal', 'club': 'kickoff', None: None}
    reader = parent()

    def evaluate(groups, controls, council, oracle):
        cases = [(t, w) for w, group in zip(labels, groups, strict=True) for t in group]
        cases += [(t, None) for t in controls]
        counts = Counter(right=0, wrong=0, missing=0, unsupported=0, abstained=0, calls=0)
        trace = []
        for context, world in cases:
            text = known[world] if oracle else context
            for cue in data.CUES:
                target = data.BINDINGS[labels.index(world)][cue] if world else None
                for x, y in permutations(data.TERMS, 2):
                    sentence = f'With Emil as the {x} and Lara as the {y} Omar greets the {cue}'
                    frame = parse(sentence, ('Emil', 'Lara', 'Omar'))
                    result = council.infer(reader, SCOPE, text, frame)
                    counts['calls'] += result.calls
                    trace.append((result.world, result.expert, result.answer, result.reason))
                    person = {x: 'Emil', y: 'Lara'}.get(target)
                    if person is None:
                        key = 'unsupported' if result.answer else 'abstained'
                    else:
                        expected = ('Omar', 'greets', person)
                        key = 'right' if result.answer == expected else 'wrong' if result.answer else 'missing'
                    counts[key] += 1
        return dict(counts, requests=len(trace), trace=sha256(json.dumps(trace).encode()).hexdigest())

    results = {}
    for name, groups, controls in [('eh2', contextmore11eh2.NEW, contextmore11eh2.NEUTRAL),
                                   ('eh3', reserve11eh3.BLIND, reserve11eh3.OPEN)]:
        results[name] = {arm: evaluate(groups, controls, council, False) for arm, council in arms.items()}
        for arm in ('full', 'swapped', 'absent'):
            results[name]['oracle_'+arm] = evaluate(groups, controls, arms[arm], True)
        if results[name]['full'] != results[name]['renewed']:
            raise ArithmeticError('reinstalled specialization diverged')
    return results


def study():
    c = model()
    fewer = c.remove('klinik')
    damaged = damage(c)
    fixed = correct(damaged)
    clean = c.record(SCOPE, 'werk', 'a', 'ruby', 2, 'cook')
    if fixed.heads != clean.heads or fixed.school.history == clean.school.history:
        raise ArithmeticError('repair did not preserve the later change and correction history')
    # Delayed consumers keep the input, never a cached verdict. Include absent candidates.
    queue = [(SCOPE, text, cue, x, y) for text, _ in RESERVE
             for cue in CUES for x, y in permutations(TERMS, 2)]
    before = [damaged.ask(*q).answer for q in queue]
    replayed = [fixed.ask(*q) for q in queue]
    after = [r.answer for r in replayed]
    if after != [clean.ask(*q).answer for q in queue]:
        raise ArithmeticError('late answers differ from clean history')
    delayed = dict(queued=len(queue), replay_calls=sum(r.calls for r in replayed),
                   stale_nonempty=sum(a is not None and a != b for a, b in zip(before, after)),
                   recovered=sum(a is None and b is not None for a, b in zip(before, after)))
    arms = dict(full=probe(c), empty=probe(Council(c.school)), absent=probe(fewer),
                restored=probe(fewer.install('klinik')), swapped=probe(c.swap_for_control(*WORLDS[:2])),
                damaged=probe(damaged, UPDATED), repaired=probe(fixed, UPDATED), clean=probe(clean, UPDATED))
    resumed = restart(damaged, 'repair')
    if resumed != restart(fixed, 'read') or resumed != dict(
            score=arms['clean'], digest=sha256(fixed.pack()).hexdigest()):
        raise ArithmeticError('restart mismatch')
    if (arms['full'] != arms['restored'] or arms['repaired'] != arms['clean']
            or arms['full']['right'] != 144 or arms['full']['unsupported']
            or arms['absent']['missing'] != 48 or not arms['swapped']['wrong']
            or not arms['damaged']['unsupported'] or not delayed['stale_nonempty']):
        raise ArithmeticError('control failed')
    return dict(schema='vw-el-1', historical=historical(), arms=arms, delayed=delayed, restarted=resumed,
                packed_bytes={k: len(v.pack()) for k, v in
                              [('full', c), ('absent', fewer), ('damaged', damaged), ('repaired', fixed)]})


if __name__ == '__main__':
    print(json.dumps(study() if len(sys.argv) == 1 else resume(*sys.argv[1:]), sort_keys=True))
