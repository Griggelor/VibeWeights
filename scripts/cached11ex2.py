"""Measure EX reads on a fixed active set. Only stderr carries timings."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from vibeweights.cached11ex2 import Reader

if __package__:
    from . import registry11ex as ex
else:
    import registry11ex as ex


def _check(actual, expected, phrase):
    if actual != expected:
        raise ArithmeticError('EX portfolio drift')
    # Compare complete decision paths and check the role independently.
    for text, answer in [('ofen morgens', 'assistant'), ('wind heute', 'assistant'),
                         ('ton heute', 'manager'), ('vorne brennschale', 'manager'),
                         ('ton ofen', None), ('rad', None), ('ofen '+phrase, None),
                         ('ton heute '+phrase, None), ('ofen probe vertagt', 'assistant')]:
        result = actual.branch.ask(ex.eq.SCOPE, text, ex.eq.CUE)
        if result.answer != answer or result != expected.branch.ask(ex.eq.SCOPE, text, ex.eq.CUE):
            raise ArithmeticError('EX answer drift')


def _measure(course, reader, writer, current, previous, n):
    samples = {k: [] for k in ('reference', 'cold', 'warm', 'changed_reference', 'changed')}
    paths = Counter()

    def sample(kind, expected_path, trial):
        if kind == 'cold':
            reader.clear()
        begin = perf_counter_ns()
        if expected_path:
            result, path = reader.observe()
        else:
            result, path = course.read(), None
        elapsed = perf_counter_ns()-begin
        if path != expected_path:
            raise ArithmeticError('unexpected cache path')
        if trial:
            samples[kind].append(elapsed/1e6)
            if path:
                paths[path] += 1
        _check(result, current, phrase)

    phrase, raw = previous
    ex.verify(current, [raw])
    for trial in range(6):
        sample('reference', None, trial)
        sample('cold', 'verified', trial)
        sample('warm', 'hit', trial)
    checkpoint = dict(changes=n, revision=current.revision, tip=current.tip,
                      work_bytes=(course.local/'course11er.json').stat().st_size)
    # Three actual replacements. Compare the first cached read and EX on each
    # identical new revision, alternating their order. Exclude the writes.
    for trial in range(6):
        if trial % 2 == 0:
            next_phrase = _phrase(n+trial+2)
            changed = ex.receipt(current, 0, phrase=next_phrase)
            selection = writer.select(current.revision, ex.pin(changed), replaces=ex.pin(raw))
            current = writer.read()
            if current.selection != selection:
                raise ArithmeticError('lost selection')
        else:
            current = writer.admit(selection, changed)
            phrase, raw = next_phrase, changed
        pair = [('changed', 'verified'), ('changed_reference', None)]
        for kind, path in (pair if trial % 2 else reversed(pair)):
            sample(kind, path, trial)
    times = {key: [round(x, 4) for x in (min(v), median(v), max(v))] for key, v in samples.items()}
    print(json.dumps(dict(changes=n, ms=times), sort_keys=True), file=sys.stderr)
    checkpoint.update(paths=paths, final_revision=current.revision, final_tip=current.tip)
    return checkpoint, current, (phrase, raw)


def _phrase(n):
    return 'wartezeit ende'+chr(97+n//26)+chr(97+n%26)


def run():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        writer = ex.registry(root)
        course = ex.registry(root)
        reader = Reader(course)
        current = ex.teach(writer)
        raw = ex.receipt(current, 0)
        current = ex.install(writer, current, raw)
        start = current.revision
        checkpoints = []
        for n in (8, 32, 128):
            for i in range(current.revision-start+2, n+1, 2):
                phrase = _phrase(i)
                changed = ex.receipt(current, 0, phrase=phrase)
                current = ex.install(writer, current, changed, replaces=ex.pin(raw))
                raw = changed
            checkpoint, current, (phrase, raw) = _measure(course, reader, writer, current,
                                                          (phrase, raw), n)
            checkpoints.append(checkpoint)
        withdrawn = writer.withdraw(current.revision, ex.pin(raw))
        after, path = reader.observe()
        if (after != withdrawn or path != 'verified' or after.members
                or after.branch.ask(ex.eq.SCOPE, 'ton', ex.eq.CUE).answer is not None
                or after.branch.ask(ex.eq.SCOPE, 'ofen '+phrase, ex.eq.CUE).answer != 'assistant'):
            raise ArithmeticError('withdrawal lost')
        return dict(schema='vw-ex2-1', checkpoints=checkpoints, samples=5,
                    withdrawal=dict(revision=after.revision, tip=after.tip, path=path))


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
