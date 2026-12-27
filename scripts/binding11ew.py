"""Evaluate removable contrast lessons, including replay in a fresh process."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def digest(raw):
    return sha256(raw).hexdigest()


def teach(topic, reverse):
    if __package__:
        from .discover11eq import CUE, TERMS, initial, lesson
    else:
        from discover11eq import CUE, TERMS, initial, lesson
    from vibeweights.binding11ew import Contrast, pack
    from vibeweights.discovery11eq import Experience
    from vibeweights.retention11eq3 import pack as archive

    base = initial(reverse)
    train, checks = lesson(topic, reverse, 'counter')
    links, pairs, witnesses = [], [], []
    known, new = TERMS[::-1] if reverse else TERMS
    old, short, _ = topic
    for i, phrase in enumerate(('probe vertagt', 'pruefung verschoben', 'kontrolle ausgesetzt',
                                'abnahme aufgeschoben', 'inspektion verlegt')):
        if i:
            links.append((2, len(train)))
            train.append(Experience(phrase, CUE, None, 'beta'))
            probe = ('wind' if i % 2 else 'ofen') + ' ' + phrase
            checks.append(Experience(probe, CUE, None, 'gamma' if i % 2 else 'delta'))
        if i == 2:
            original = archive(base, train, checks, links)
            n_original = len(train) + len(checks)
        subject, action = phrase.split()
        for noun, verb in (('versand', 'beendet'), ('lieferung', 'abgeschlossen')):
            pairs.append(Contrast(f'{old} {phrase} {noun} {verb}',
                                  f'{old} {subject} {verb} {noun} {action}', known, 'alpha'))
            witnesses.append(Contrast(f'{short} {noun} {verb} {phrase}',
                                      f'{short} {noun} {action} {subject} {verb}', new, 'gamma'))
    upgraded = archive(base, train, checks, links)
    extra = pack(upgraded, digest(upgraded), base.pin, pairs, witnesses)
    n = len(train) + len(checks)
    return (base.pin, original, upgraded, extra), (n_original, n, n + 2*(len(pairs)+len(witnesses)))


def panel(topic, reverse):
    if __package__:
        from .discover11eq import TERMS
    else:
        from discover11eq import TERMS
    k, n = TERMS[::-1] if reverse else TERMS
    old, short, long = topic
    return dict(
        retained=[('ofen kohle', k), ('wind regatta', k), (f'{long} unversehrt', n),
                  (f'{short} verpackt', n)],
        simple=[(f'{old} probe nochmals vertagt', None), (f'verschoben {short} pruefung', None),
                (f'{long} kontrolle dauerhaft ausgesetzt', None)],
        reformulated=[(f'{short} abnahme nun aufgeschoben', None),
                      (f'{old} inspektion kurzfristig verlegt', None)],
        separate=[(f'{long} pruefung abgeschlossen versand verschoben', n),
                  (f'lieferung ausgesetzt kontrolle beendet {old}', k),
                  (f'{short} probe beendet lieferung vertagt', n),
                  (f'{old} versand aufgeschoben abnahme abgeschlossen', k),
                  (f'inspektion beendet lieferung verlegt {long}', n)],
        linked=[(f'{long} pruefung verschoben versand abgeschlossen', None),
                (f'lieferung beendet kontrolle ausgesetzt {old}', None),
                (f'{short} probe vertagt lieferung beendet', None),
                (f'{old} versand abgeschlossen abnahme aufgeschoben', None),
                (f'inspektion verlegt lieferung beendet {long}', None)],
        negation=[(f'{short} pruefung nicht verschoben', None),
                  (f'{old} probe beendet lieferung nie vertagt', None),
                  (f'{long} keine inspektion geplant', None)],
        unclear=[(f'{short} pruefung versand verschoben', None),
                 (f'{old} kontrolle kontrolle beendet versand ausgesetzt', None),
                 (f'{long} abnahme oder versand aufgeschoben', None),
                 (f'{old} probe beendet versand vertagt lieferung vertagt', None)],
        unsupported=[(f'{short} pruefung gelungen versand verschoben', n),
                     (f'{old} kontrolle beendet transport ausgesetzt', k),
                     (f'{long} probe beendet versand vertagt lieferung angekommen', n)],
        unseen=[(f'{long} begutachtung abgesagt', None), (f'{old} revision verschleppt', None)])


def observe(receipts, scope, cue, questions):
    from vibeweights.binding11ew import restore
    from vibeweights.retention11eq3 import restore as replay

    parent, original, upgraded, extra = receipts
    eq = replay(original, digest(original), parent)
    more = replay(upgraded, digest(upgraded), parent)
    bound = restore(extra, digest(extra), upgraded, digest(upgraded), parent)
    revoked = bound.revoke()
    if revoked != more or revoked.rollback().pin != parent:
        raise ArithmeticError('rollback changed the underlying branch')

    def trace(result, path):
        return [result.answer, result.reason, result.expert, result.world, path]

    out = []
    for text in questions:
        a, b = eq.ask(scope, text, cue), more.ask(scope, text, cue)
        c, path = bound.decide(scope, text, cue)
        if revoked.ask(scope, text, cue) != b:
            raise ArithmeticError('revocation drift')
        if c != b and (path != 'separate' or b.reason != 'withheld' or not c.calls):
            raise ArithmeticError('unexplained change')
        out.append([trace(a, 'eq3'), trace(b, 'eq3'), trace(c, path),
                    [None, 'abstain', None, None, 'abstain']])
    return out


def restart():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

    def load(pin):
        if len(pin) != 64 or any(c not in 'abcdef0123456789' for c in pin):
            raise ValueError('bad receipt path')
        path = Path(pin)
        if path.is_symlink() or path.stat().st_size > 48 << 20:
            raise ValueError('invalid receipt file')
        raw = path.read_bytes()
        if digest(raw) != pin:
            raise ValueError('receipt mismatch')
        return raw

    answers = []
    for parent, pins, scope, cue, texts in json.load(sys.stdin):
        answers.append(observe((parent, *map(load, pins)), scope, cue, texts))
    print(json.dumps(answers))


def run():
    if __package__:
        from .discover11eq import CUE, SCOPE, TOPICS
    else:
        from discover11eq import CUE, SCOPE, TOPICS
    names = ('eq3', 'more', 'binding', 'abstain')
    arms = {name: dict(scores={}, paths=Counter(), responses=0, bytes=0) for name in names}
    expected, manifest, gold = [], [], []
    with TemporaryDirectory() as work:
        for reverse in (False, True):
            for topic in TOPICS:
                receipts, costs = teach(topic, reverse)
                parent, orig, more, extra = receipts
                sizes = (len(orig), len(more), len(more)+len(extra))
                for name, count, size in zip(names[:3], costs, sizes, strict=True):
                    arms[name]['responses'] += count
                    arms[name]['bytes'] += size
                questions, labels = [], []
                for group, rows in panel(topic, reverse).items():
                    for text, answer in rows:
                        questions.append(text)
                        labels.append((group, answer))
                gold.append(labels)
                pins = []
                for raw in receipts[1:]:
                    pins.append(digest(raw))
                    (Path(work) / pins[-1]).write_bytes(raw)
                manifest.append([parent, pins, SCOPE, CUE, questions])
                expected.append(observe(receipts, SCOPE, CUE, questions))
        cmd = [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--restore']
        after = json.loads(subprocess.check_output(cmd, cwd=work, timeout=30,
                                                   input=json.dumps(manifest).encode()))
    if after != expected:
        raise ArithmeticError('replay drift')
    for labels, rows in zip(gold, after, strict=True):
        for (group, target), choices in zip(labels, rows, strict=True):
            for name, (answer, reason, expert, _, path) in zip(names, choices, strict=True):
                counts = arms[name]['scores'].setdefault(group, Counter())
                counts['withheld' if answer is None and target is None else
                       'lost' if answer is None else 'correct' if answer == target else 'wrong'] += 1
                arms[name]['paths'][f'{path}/{reason}/{int(expert is not None)}'] += 1
    return dict(schema='vw-ew-study-1', branches=len(after), questions=sum(map(len, after)),
                replay=digest(json.dumps(after, separators=(',', ':')).encode()), arms=arms)


if __name__ == '__main__':
    if sys.argv[1:] == ['--restore']:
        restart()
    elif len(sys.argv) == 1:
        print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
    else:
        raise SystemExit('usage: binding11ew.py')
