"""Small controlled EW2 challenge. Run with PYTHONPATH=src:scripts."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__' and sys.argv[1:] == ['--replay']:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from vibeweights.binding11ew import restore as replay
from vibeweights.contrast11ew2 import Review, learn, pack, restore

NAMES = ('ew', 'guard', 'reviewed', 'unscoped')
PAIRS = ('probe vertagt', 'pruefung verschoben', 'kontrolle ausgesetzt',
         'abnahme aufgeschoben', 'inspektion verlegt')


def pin(raw):
    return sha256(raw).hexdigest()


def reviews(topic):
    old, short, _ = topic
    # In this small simulated domain a sample or an acceptance appointment
    # moved to another room is still actionable. No rule for all "verlegt".
    cases = (('probe verschoben', False), ('pruefung vertagt', False),
             ('kontrolle aufgeschoben', False), ('probe verlegt', True),
             ('abnahme verlegt', True), ('pruefung bestanden', True),
             ('inspektion verschoben', True), ('kontrolle erfolgt', True))
    lessons = tuple(Review(old+' '+words, y, 'beta') for words, y in cases)
    checks = tuple(Review(short+' '+words, y if i != 6 else False, 'delta')
                   for i, (words, y) in enumerate(cases[:-1]))
    return lessons, checks


def panel(topic, reverse):
    if __package__:
        from .discover11eq import TERMS
    else:
        from discover11eq import TERMS
    long = topic[2]
    opposite = 'wind' if topic[0] == 'ofen' else 'ofen'
    answer = TERMS[int(not reverse)]

    def rows(phrases, expected=None):
        return [(long+' '+s, expected) for s in phrases]

    return dict(
        original=rows(PAIRS),
        crossed_reject=rows(('probe verschoben', 'pruefung vertagt', 'kontrolle aufgeschoben')),
        crossed_permit=rows(('probe verlegt', 'abnahme verlegt'), answer),
        unreviewed_reject=rows(('inspektion vertagt', 'abnahme ausgesetzt')),
        unreviewed_permit=rows(('kontrolle verlegt',), answer),
        familiar=rows(('pruefung beendet', 'inspektion abgeschlossen', 'versand verschoben'), answer),
        new_permit=rows(('pruefung bestanden',), answer),
        new_unreviewed=rows(('pruefung gelungen', 'inspektion erfolgreich'), answer),
        conflict=rows(('inspektion verschoben',)),
        single=rows(('kontrolle erfolgt',), answer),
        unclear=rows(('pruefung oder versand abgesagt', 'probe eventuell abgesagt',
                      'pruefung keinesfalls abgesagt', 'kontrolle wohl erledigt',
                      'probe probe verlegt', 'pruefung bestanden oder vertagt',
                      'inspektion moeglicherweise beendet', 'probe ungewiss')),
        novel=rows(('begutachtung abgesagt', 'revision verschleppt')),
        shifted_permit=[(opposite+' abnahme verlegt', TERMS[int(reverse)])],
        shifted=[(opposite+' probe verlegt', None)],
        third=rows(('probe verlegt versand beendet',), answer))


def observe(payload):
    raw, digest, ew, ew_pin, eq, eq_pin, parent, scope, cue, questions = payload
    args = ew.encode(), ew_pin, eq.encode(), eq_pin, parent
    base = replay(*args)
    guard = learn(base)
    reviewed = restore(raw.encode(), digest, *args)
    # Ablation only. Extend every vote to every world, including those
    # without any feedback. Never persisted as a valid lesson.
    labels = base.revoke().active.council.school.router.labels
    unscoped = replace(reviewed, relations=tuple(sorted({
        ((pair, world), verdict) for (pair, _), verdict in reviewed.relations for world in labels})))
    revoked = reviewed.revoke()
    if revoked != base or revoked.revoke().rollback().pin != parent:
        raise ArithmeticError('changed parent')
    out = []
    for text in questions:
        before = base.decide(scope, text, cue)
        if revoked.decide(scope, text, cue) != before:
            raise ArithmeticError('revocation drift')
        row = []
        variants = (guard, reviewed, unscoped)
        for result, path in (before, *(m.decide(scope, text, cue) for m in variants)):
            if (result.answer is not None or before[0].answer is None or before[1] == 'separate') and result != before[0]:
                raise ArithmeticError('changed protected answer')
            row.append([result.answer, result.reason, result.world, result.expert, path])
        out.append(row)
    return out


def run():
    if __package__:
        from . import binding11ew as ew
        from .discover11eq import CUE, SCOPE, TOPICS
    else:
        import binding11ew as ew
        from discover11eq import CUE, SCOPE, TOPICS

    payloads, gold, expected = [], [], []
    costs = Counter()
    for topic, reverse in product(TOPICS, (False, True)):
        (parent, _, eq, binding), counts = ew.teach(topic, reverse)
        args = binding, pin(binding), eq, pin(eq), parent
        lessons, checks = reviews(topic)
        raw = pack(*args, lessons, checks)
        costs.update(ew_responses=counts[-1], ew_bytes=len(binding)+len(eq),
                     extra_responses=len(lessons)+len(checks), extra_bytes=len(raw))
        entries = [('previous/'+k, text, y) for k, cases in ew.panel(topic, reverse).items()
                   for text, y in cases]
        entries += [(k, text, y) for k, cases in panel(topic, reverse).items() for text, y in cases]
        entries += [('diag/same' if a == b else 'diag/cross',
                     f"{anchor} {a.split()[0]} {b.split()[1]}", None)
                    for a, b, anchor in product(PAIRS, PAIRS, topic)]
        gold.append([(k, y) for k, _, y in entries])
        payload = [raw.decode(), pin(raw), binding.decode(), pin(binding), eq.decode(), pin(eq),
                   parent, SCOPE, CUE, [t for _, t, _ in entries]]
        payloads.append(payload)
        expected.append(observe(payload))
    with TemporaryDirectory() as work:
        cmd = [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--replay']
        actual = json.loads(subprocess.check_output(cmd, cwd=work, timeout=30,
                                                    input=json.dumps(payloads).encode()))
    if actual != expected:
        raise ArithmeticError('changed replay')
    scores = {name: {} for name in NAMES}
    calls = Counter()
    for cases, answers in zip(gold, actual, strict=True):
        for (group, target), choices in zip(cases, answers, strict=True):
            # All three gates consulted the same EW head before filtering.
            calls[group.split('/')[0] if '/' in group else 'challenge'] += int(choices[0][3] is not None)
            if group.startswith('previous/') and any(row[:4] != choices[0][:4] for row in choices):
                raise ArithmeticError('changed previous decision')
            for name, (y, _, _, _, path) in zip(NAMES, choices, strict=True):
                tally = scores[name].setdefault(group, Counter())
                if group.startswith('diag/'):
                    tally[path] += 1
                else:
                    tally[('right' if y == target else 'wrong') if y is not None else
                          ('lost' if target is not None else 'abstained')] += 1
    return dict(schema='vw-ew2-study-1', branches=len(actual), scores=scores, costs=costs,
                ew_calls_per_arm=calls,
                replay=pin(json.dumps(actual, separators=(',', ':')).encode()))


if __name__ == '__main__':
    if sys.argv[1:] == ['--replay']:
        print(json.dumps([observe(p) for p in json.load(sys.stdin)]))
    elif len(sys.argv) == 1:
        print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
    else:
        raise SystemExit('usage: contrast11ew2.py')
