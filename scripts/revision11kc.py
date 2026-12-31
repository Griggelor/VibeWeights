"""Lokale Geberrevisionen im isolierten JV-Versuch, nur für vertrauenswürdige Pakete."""
import argparse
from pathlib import Path
import sys


def main(args):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    subs = parser.add_subparsers(dest='action', required=True)
    for name, fields, help_text in [
            ('init', 'jv out', 'Reinen Eigenstand von JV übernehmen'),
            ('status', 'state', 'Aktuelle Kennungen und Vorgänger je Linie ausgeben'),
            ('put', 'state line prior package out', 'Geber aufnehmen oder ersetzen'),
            ('drop', 'state line prior out', 'Aktiven Geber entziehen'),
            ('retrain', 'state prior jsonl out', 'Eigenunterricht vollständig ersetzen'),
            ('snapshot', 'state out', 'Aktuellen JV-Empfänger separat ausgeben'),
            ('compile', 'state folder', 'JV-Einsatzkopf und Klassentabelle erzeugen')]:
        sub = subs.add_parser(name, help=help_text, allow_abbrev=False)
        for field in fields.split():
            sub.add_argument(field, help='Token aus status, bei neuer Linie new'
                             if field == 'prior' else None)
        if name in ('put', 'retrain'):
            sub.add_argument('--restore', action='store_true',
                             help='Bekannten früheren Inhalt derselben Linie wiederherstellen')
        if name == 'put':
            sub.add_argument('--same-classes', action='store_true', required=True,
                             help='Gleiche Bedeutung und Anzahl der Klassen vorab geprüft')
    a = parser.parse_args(args)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
    from vibeweights.revision11kc import Revision, CopyError, io
    if a.action == 'init':
        state = Revision.init(a.jv)
    else:
        state = Revision.load(a.state)
        if a.action == 'status':
            print(io.wire(state.status()).decode())
            return 0
        if a.action == 'snapshot':
            state.receiver().save(a.out)
            return 0
        if a.action == 'compile':
            state.receiver().compile(a.folder)
            return 0
        if a.action == 'put':
            try:
                state = state.put(a.line, a.prior, a.package,
                                  same_classes=a.same_classes, restore=a.restore)
            except CopyError:
                print('Kopie abgewiesen.', file=sys.stderr)
                return 3
        elif a.action == 'drop':
            state = state.drop(a.line, a.prior)
        elif a.action == 'retrain':
            state = state.retrain(a.prior, a.jsonl, restore=a.restore)
    state.save(a.out)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main(sys.argv[1:]))
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits.') from None
    except (OSError, ValueError, RecursionError, ArithmeticError):
        raise SystemExit('Revision, Klassensatz, Eingabe oder Ziel ungültig.') from None
