"""Lokale JS-Gewichtsübertragung für ein gemeinsames geschlossenes Klassensystem."""
import argparse
from pathlib import Path
import subprocess
import sys

SRC = Path(__file__).resolve().parents[1]/'src'


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        'Nur eigene, vertrauenswürdige Pakete verwenden. Gewichte können Informationen '
        'über Beispiele preisgeben. Gleich viele Klassen garantieren keine gleiche Bedeutung.'))
    subs = parser.add_subparsers(dest='command', required=True)
    for name, usage, fields in [
            ('train', 'Lokale Revision aus JSONL erzeugen', 'jsonl out'),
            ('export', 'Nur eigene Zeilen ohne Namen ausgeben', 'state out'),
            ('add', 'Eine geprüfte Quelle aufnehmen', 'state package out'),
            ('list', 'Quellenkennungen ausgeben', 'state'),
            ('retrain', 'Eigenen Unterricht vollständig ersetzen', 'state jsonl out'),
            ('remove', 'Eine Quelle anhand der vollständigen Kennung entfernen', 'state source out'),
            ('compile', 'JO-Kopf und lokale Namen in neuem Ordner ablegen', 'state folder'),
            ('predict', 'Im frischen Prozess nur den Einsatzordner verwenden', 'folder jsonl')]:
        sub = subs.add_parser(name, help=usage)
        for field in fields.split():
            sub.add_argument(field)
        if name == 'add':
            sub.add_argument('--same-classes', action='store_true', required=True,
                             help='Gleiche Bedeutung und Zahl aller Klassen vorab geprüft')
    return parser.parse_args(argv)


def main(argv):
    args = arguments(argv)
    action = args.command
    if action == 'predict':
        worker = SRC/'vibeweights/deploy11jv.py'
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', str(worker),
                                 args.folder, args.jsonl], timeout=120, check=False)
        return int(result.returncode != 0)
    sys.path.insert(0, str(SRC))
    from vibeweights import transfer11jv as jv
    if action == 'train':
        state = jv.Receiver(*jv.train(args.jsonl), {})
    else:
        state = jv.Receiver.load(args.state)
        if action == 'export':
            jv.fresh(args.out, jv.source(state.own))
            print(jv.identity(state.own))
            return 0
        if action == 'list':
            for key in state.sources:
                print(key)
            return 0
        if action == 'compile':
            state.compile(args.folder)
            return 0
        if action == 'add':
            state = state.add(args.package, same_classes=args.same_classes)
        elif action == 'remove':
            state = state.remove(args.source)
        elif action == 'retrain':
            state = state.retrain(args.jsonl)
        else:
            raise ValueError('unbekannter Befehl')
    state.save(args.out)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main(sys.argv[1:]))
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits. Neue Revision unter anderem Namen anlegen.') from None
    except (OSError, ValueError, ArithmeticError, RecursionError, subprocess.TimeoutExpired):
        raise SystemExit('Eingaben, Klassenvertrag oder Ausgabeziel ungültig. Vorgang abgebrochen.') from None
