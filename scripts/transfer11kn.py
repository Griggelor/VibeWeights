"""KN-Labor für Teilimport mit unterschiedlichen Klassen und getrenntem Entzug."""
import argparse
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))

from vibeweights.transfer11kn import Local, Revision, io


def main(args):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     epilog='Nur vertrauenswürdige JV-Pakete. Falsche Zuordnung möglich.')
    subs = parser.add_subparsers(dest='action', required=True)
    for name, fields, help_text in [
            ('init', 'jsonl out', 'Unterricht mit mindestens zwei Beispielen je Klasse binden'),
            ('status', 'state', 'Aktive Pakete und Vorgängerkennungen zeigen'),
            ('put', 'state line prior package out', 'Linie aufnehmen oder ersetzen, zuerst prior=new'),
            ('drop', 'state line prior out', 'Linie mit aktueller Vorgängerkennung entziehen'),
            ('compile', 'state jsonl folder', 'Mit demselben Eigenunterricht neu auswählen und einsetzen')]:
        sub = subs.add_parser(name, help=help_text, allow_abbrev=False)
        for field in fields.split():
            sub.add_argument(field)
        if name == 'put':
            sub.add_argument('--restore', action='store_true', help='Früheres Paket derselben Linie')
        if name in ('put', 'compile'):
            sub.add_argument('--lab-partial', action='store_true', required=True)
    a = parser.parse_args(args)
    if a.action == 'init':
        state = Revision.init(Local.train(a.jsonl))
    else:
        state = Revision.load(a.state)
        if a.action == 'put':
            state = state.put(a.line, a.prior, a.package, lab_partial=a.lab_partial, restore=a.restore)
        elif a.action == 'drop':
            state = state.drop(a.line, a.prior)
        elif a.action == 'compile':
            result = state.compile(Local.train(a.jsonl), a.folder, lab_partial=a.lab_partial)
            print(io.wire(result).decode())
            return
        else:
            print(io.wire(state.status()).decode())
            return
    state.save(a.out)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits.') from None
    except (OSError, ValueError, RecursionError, ArithmeticError):
        raise SystemExit('Ungültiger Stand, Vorgänger, Unterricht, Geber oder Ziel.') from None
