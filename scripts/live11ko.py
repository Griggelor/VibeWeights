"""KO-Labor für verzögerten JV-Eigenunterricht mit zeitweise zugelassenem KD-Geber."""
import argparse
from collections import deque
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path[:0] = [str(ROOT/'src'), str(ROOT)]

import numpy as np

from scripts import assess11kd as kd
from scripts.feedback11kh import InputError, packages
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights.intent11jo import ridge, unit
from vibeweights.portable11jo import predict
from vibeweights.retire11km import Gate


def _read(path, seen):
    records = io.read(path, training=True)
    for vector, _ in records:
        key = vector.astype('<i2').tobytes()
        if key in seen:
            raise InputError('Mehrfacher JO-Merkmalsvektor im lokalen Unterricht.')
        seen.add(key)
    return records


def _group(records, names):
    groups = {name: [] for name in names}
    for x, name in records:
        if name not in groups:
            raise InputError('Abweichende lokale Klassenliste.')
        groups[name].append(x)
    sizes = {len(rows) for rows in groups.values()}
    if len(sizes) != 1 or next(iter(sizes)) % 2:
        raise InputError('Je Klasse gleich viele Beispiele in gerader Anzahl erforderlich.')
    return np.stack(list(groups.values()))


def _sort(rows):
    # Same deterministic order as JV.train, including after appending a lesson.
    return np.stack([sorted(block, key=lambda x: x.astype('<i2').tobytes()) for block in rows])


def _fit(rows, local_keys, sources):
    head = unit(ridge(rows))
    key = jv.identity(head)
    if key in sources:
        raise InputError('Geber ist eine Kopie des Eigenunterrichts.')
    local_keys.add(key)
    return head


def _forecast(decision, x, history, own, model, bank):
    local = predict(x, own)[0]
    if not decision.check:
        return local, None, None
    state = kd.jy.Local(history, own, kd.jy.ju.calibrate(history))
    offer = kd.decide(model, state, bank)
    head = kd.jy.compile_head(own, [offer])
    return local, predict(x, head)[0], int(np.any(head != own, axis=1).sum())


def _schedule(sources, lessons, switch, withdraw, lag):
    if (type(lag) is not int or lag < 0 or type(withdraw) is not int
            or not 1 <= withdraw <= len(lessons) or len(sources) not in (1, 2)
            or (len(sources) == 1 and switch is not None)
            or (len(sources) == 2 and (type(switch) is not int or not 1 <= switch < withdraw))):
        raise InputError('Ungültige Folge von Gebern, Wechsel, Verzögerung oder Entzug.')


def run(initial, folder, sources, lessons, *, lab, switch=None, withdraw=None, lag=0):
    if lab is not True:
        raise InputError('Laborwahl --lab erforderlich.')
    if Path(folder).exists() or Path(folder).is_symlink():
        raise FileExistsError
    end = len(lessons) if withdraw is None else withdraw
    _schedule(sources, lessons, switch, end, lag)
    seen, local_keys, source_keys = set(), set(), set()
    first = _read(initial, seen)
    names = io.classes(sorted({name for _, name in first}))
    ids = {name: i for i, name in enumerate(names)}
    history = _sort(_group(first, names))
    own = _fit(history, local_keys, source_keys)
    model = kd.load(kd.ARCHIVE/'kd_fit.json')
    gate = Gate('learned', len(names))
    pending, steps = deque(), []
    totals = dict(n=0, correct=0, local=0, repairs=0, harms=0, checks=0, probes=0, uses=0)

    def deliver():
        nonlocal own, history
        d, records, local, aided = pending.popleft()
        block = _sort(_group(records, names))
        truth = np.array([ids[name] for _, name in records], dtype=np.int64)
        gate.feedback(d.step, truth)
        old = local == truth
        new = (aided if d.use else local) == truth
        totals['correct'] += int(new.sum())
        totals['local'] += int(old.sum())
        totals['repairs'] += int((new & ~old).sum())
        totals['harms'] += int((old & ~new).sum())
        _fit(block, local_keys, source_keys)
        history = _sort(np.concatenate((history, block), axis=1))
        own = _fit(history, local_keys, source_keys)

    for i, path in enumerate(lessons):
        if i == 0 or i == switch:
            version = 1 if i == 0 else 2
            keys, banks = packages([sources[version-1]], len(names))
            key, bank = keys[0], banks[0]
            if key in source_keys or key in local_keys:
                raise InputError('Wiederholter Geber oder Kopie des Eigenunterrichts.')
            source_keys.add(key)
        if i == end:
            key, bank, version = None, None, 0
        decision = gate.decide(i, key)
        records = _read(path, seen)
        questions = np.stack([x for x, _ in records])
        local, aided, changed = _forecast(decision, questions, history, own, model, bank)
        gate.record(i, local, aided)
        pending.append((decision, records, local, aided))
        n = len(records)
        steps.append(dict(step=i, version=version, mode=decision.reason, n=n,
                          learned=i+1-len(pending), changed_rows=changed))
        totals['n'] += n
        totals['checks'] += n * decision.check
        totals['probes'] += n * (decision.check and not decision.use)
        totals['uses'] += n * decision.use
        if len(pending) > lag:
            deliver()

    if end == len(lessons):
        # Terminal withdrawal has no requests. Invalidate before draining labels.
        gate.decide(end, None)
    tail = len(pending)
    while pending:
        deliver()
    jv.Receiver(names, own, {}).compile(folder)
    return dict(schema='vw-live-1', steps=steps, totals=totals, withdraw=end,
                lag=lag, tail=tail, classes=len(names), learned_per_class=history.shape[1])


class _Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error('Doppelte Zeitangabe.')
        setattr(namespace, self.dest, values)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse can echo paths or malformed private data in its diagnostic.
        super().error('Optionen prüfen. --lab ist erforderlich. Siehe --help.')


def main(args):
    p = _Parser(description=__doc__, allow_abbrev=False,
                epilog='Ausschließlich vertrauenswürdige Pakete verwenden. Der Einsatzordner '
                       'enthält nur den nach allen Rückmeldungen lokal gelernten Stand. '
                       'Ein früherer Export bleibt bestehen.')
    p.add_argument('initial', help='Erstunterricht als JV-JSONL')
    p.add_argument('folder', help='Freier Einsatzordner')
    p.add_argument('--lab', action='store_true', required=True, help='Laborversuch ausdrücklich wählen')
    p.add_argument('--source', action='append', required=True, help='JV-Geber, optional zweite Version')
    p.add_argument('--lesson', action='append', required=True,
                   help='Neue JV-JSONL pro Schritt, in zeitlicher Reihenfolge wiederholen')
    p.add_argument('--switch', type=int, action=_Once, help='Erster Schritt der zweiten Version, Zählung ab 0')
    p.add_argument('--withdraw', type=int, action=_Once, help='Erster Schritt ohne Geber, sonst am Ende')
    p.add_argument('--lag', type=int, action=_Once, help='Zusätzliche Schritte bis zur Rückmeldung')
    a = p.parse_args(args)
    report = run(a.initial, a.folder, a.source, a.lesson, lab=a.lab, switch=a.switch,
                 withdraw=a.withdraw, lag=0 if a.lag is None else a.lag)
    print(io.wire(report).decode('ascii'))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits. Freien Einsatzordner wählen.') from None
    except InputError as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, ArithmeticError, RecursionError, np.linalg.LinAlgError):
        raise SystemExit('Unterricht, Geber, KD-Modell oder Ausgabeziel ungültig.') from None
