"""Reproduce the EQ3 receipt experiment and compare answers across processes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


def read_after_restart():
    # The child has no lesson generator, teacher, previous answers or gold.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
    from vibeweights.retention11eq3 import restore
    results = []
    for pin, parent_pin, scope, cue, questions in json.load(sys.stdin):
        if type(pin) is not str or not re.fullmatch('[a-f0-9]{64}', pin) or Path(pin).is_symlink():
            raise ValueError('invalid receipt path')
        with Path(pin).open('rb') as f:
            branch = restore(f.read((48 << 20) + 1), pin, parent_pin)
        results.append(observe(branch, scope, cue, questions))
    print(json.dumps(results, sort_keys=True))


def observe(branch, scope, cue, questions):
    rows = []
    for text in questions:
        r = branch.ask(scope, text, cue)
        rows.append([r.answer, r.reason, r.expert])
    parent = branch.rollback()
    original = [parent.council.ask(scope, text, cue, *parent.council.school.terms).answer
                for text in questions]
    return dict(rows=rows, parent=parent.pin, original=original, active=branch.active.pin)


def panel(topic, known, new):
    old, short, long = topic
    return dict(
        retained=[(f'{old} morgens', known), (f'{long} transportiert', new),
                  (f'{short} trocken', new)],
        original=[(f'vertagt {short} probe gestern', None), (f'{old} neue probe vertagt', None)],
        alternative=[(f'verschoben {old} pruefung spaeter', None),
                     (f'{long} pruefung erneut verschoben', None),
                     (f'ausgesetzt {short} heute kontrolle', None),
                     (f'{old} kontrolle vorerst ausgesetzt', None)],
        harmless=[(f'{old} pruefung bestanden', known), (f'{short} lieferung verschoben', new),
                  (f'{long} kontrolle beendet', new), (f'{old} versand ausgesetzt', known)],
        unrelated=[(f'{old} pruefung bestanden lieferung verschoben', known),
                   (f'{short} kontrolle beendet versand ausgesetzt', new)],
        unseen=[(f'{old} abnahme aufgeschoben', None), (f'{short} inspektion verlegt', None)])


def run():
    if __package__:
        from .discover11eq import CUE, SCOPE, TERMS, TOPICS, initial, lesson
    else:
        from discover11eq import CUE, SCOPE, TERMS, TOPICS, initial, lesson
    from vibeweights.discovery11eq import Experience, confirm, propose
    from vibeweights.retention11eq3 import pack

    report = {}
    manifest, expected, scoring = [], [], []
    with TemporaryDirectory() as work:
        for mode in ('original', 'expanded'):
            stats = dict(scores={}, bytes=0, responses=0, branches=0)
            report[mode] = stats
            for reverse in (False, True):
                base = initial(reverse)
                for topic in TOPICS:
                    train, checks = lesson(topic, reverse, 'counter')
                    links = []
                    if mode == 'expanded':
                        for phrase, probe, witness in (
                            ('pruefung verschoben', 'wind pruefung verschoben', 'gamma'),
                            ('kontrolle ausgesetzt', 'ofen kontrolle ausgesetzt', 'delta')):
                            links.append((2, len(train)))
                            train.append(Experience(phrase, CUE, None, 'beta'))
                            checks.append(Experience(probe, CUE, None, witness))
                    raw = pack(base, train, checks, links)
                    pin = sha256(raw).hexdigest()
                    with (Path(work) / pin).open('xb') as f:
                        f.write(raw)
                    stats['branches'] += 1
                    stats['bytes'] += len(raw)
                    stats['responses'] += len(train) + len(checks)
                    before = confirm(propose(base, SCOPE, train), SCOPE, checks)
                    cases = panel(topic, *TERMS[::(-1 if reverse else 1)])
                    questions = [text for group in cases.values() for text, _ in group]
                    manifest.append([pin, base.pin, SCOPE, CUE, questions])
                    expected.append(observe(before, SCOPE, CUE, questions))
                    scoring.append((mode, cases))
        cmd = [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--restore']
        after = json.loads(subprocess.check_output(cmd, input=json.dumps(manifest).encode(),
                                                   cwd=work, timeout=30))
    if after != expected:
        raise ArithmeticError('branch or rollback drift after restart')
    for result, request, (mode, cases) in zip(after, manifest, scoring, strict=True):
        if result['parent'] != request[1] or result['original'][1:3] != [None, None]:
            raise ArithmeticError('parent mismatch or residual specialization')
        results = iter(result['rows'])
        for group, panel_rows in cases.items():
            counts = report[mode]['scores'].setdefault(group, Counter())
            for _, gold in panel_rows:
                answer, reason, _ = next(results)
                if answer is None and reason != 'withheld':
                    raise ArithmeticError('unattributed abstention')
                counts['withheld' if gold is None and answer is None else
                       'lost' if answer is None else 'correct' if answer == gold else 'wrong'] += 1
    return dict(schema='vw-eq3-study-1', published=0, restored=len(after),
                answers=sum(len(r['rows']) for r in after), arms=report)


if __name__ == '__main__':
    if sys.argv[1:] == ['--restore']:
        read_after_restart()
    elif len(sys.argv) == 1:
        print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
    else:
        raise SystemExit('usage: retain11eq3.py')
