"""Isolierter Teilimport für unterschiedlich große JV-Quellen. Keine Garantie gleicher Klassen."""
import argparse
from pathlib import Path
import sys


def main(args):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     epilog='Nur vertrauenswürdige Pakete verwenden. Zuordnungen können falsch sein.')
    subs = parser.add_subparsers(dest='action', required=True)
    for name, fields, help_text in [
            ('train', 'jsonl out', 'Lokale Richtungen aus eigenem Unterricht lernen'),
            ('add', 'state package out', 'JV-Paket für die Teilprüfung aufnehmen'),
            ('drop', 'state key out', 'Paket mit vollständiger Kennung entziehen'),
            ('status', 'state', 'Quellen und tatsächlich ausgewählte Plätze zeigen'),
            ('compile', 'state folder', 'Separaten JO-Kopf mit JV-Klassentabelle bilden')]:
        sub = subs.add_parser(name, help=help_text, allow_abbrev=False)
        for field in fields.split():
            sub.add_argument(field)
        if name == 'train':
            sub.add_argument('--regression', action='store_true',
                             help='KF.9-Diagnose mit zwei zusätzlichen lokalen Regressionen')
        if name in ('add', 'compile'):
            sub.add_argument('--lab-partial', action='store_true', required=True,
                             help='Bekanntes Risiko falscher oder fehlender Zuordnungen im Labor')
    a = parser.parse_args(args)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
    from vibeweights.unequal11kf import Receiver, io
    if a.action == 'train':
        state = Receiver.train(a.jsonl, regression=a.regression)
    else:
        state = Receiver.load(a.state)
        if a.action == 'add':
            state = state.add(a.package, lab_partial=a.lab_partial)
        elif a.action == 'drop':
            state = state.drop(a.key)
        else:
            report = (state.compile(a.folder, lab_partial=a.lab_partial)
                      if a.action == 'compile' else state.project()[1])
            report['calibration'] = ('regression' if state.calibration is not None else
                                     'abstain' if state.cutoff is None else 'means')
            print(io.wire(report).decode())
            return
    state.save(a.out)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits.') from None
    except (OSError, ValueError, RecursionError, ArithmeticError):
        raise SystemExit('Ungültiger Unterricht, Quelle, Stand oder Ziel.') from None
