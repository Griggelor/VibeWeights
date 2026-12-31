"""KU-Labor für einen lokalen JV-Einsatzkopf mit optionalem Geber und gelernter Auswahl."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path[:0] = [str(ROOT/'src'), str(ROOT)]

import numpy as np

from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


HISTORY = ROOT/'docs/evidence/pt11/lease11kk/kr.json'


class InputError(ValueError):
    """Only fixed messages may reach the CLI."""


def _select(initial, source, price):
    # The withdrawal path must work without the study code or its archives.
    from scripts import holdout11ks as ks, live11ko as ko
    kr = ks.kr
    policy = ks.policies(HISTORY.read_bytes())['learned']
    records = ko._read(initial, set())
    names = io.classes(sorted({name for _, name in records}))
    if len(names) != policy.classes:
        raise InputError('Die gelernte Strategie erwartet acht lokale Klassen.')
    examples = ko._sort(ko._group(records, names))
    keys, banks = ko.packages([source], len(names))
    state = kr.kl.jy.Local.fit(examples)
    if keys[0] == jv.identity(state.own):
        raise InputError('Der Geber ist eine Kopie des Eigenkopfs.')
    features = kr.prepare(examples, state, banks[0])
    method = kr.METHODS[policy.choose([features], price)[0]]
    kd = kr.kl.kd
    model = kd.load(kd.ARCHIVE/'kd_fit.json') if method == 'kd' else None
    head = kr.compile_one(method, examples, state, banks[0], model)
    changed = int(np.any(head != state.own, axis=1).sum())
    return names, head, method, changed, examples.shape[1]


def build(initial, folder, *, source=None, price, lab):
    if lab is not True:
        raise InputError('Laborwahl --lab erforderlich.')
    if type(price) is not int or price not in (1, 4):
        raise InputError('Fehlerpreis 1 oder 4 erforderlich.')
    if Path(folder).exists() or Path(folder).is_symlink():
        raise FileExistsError
    if source is None:
        names, head = jv.train(initial)
        method, changed, count = 'own', 0, None
    else:
        names, head, method, changed, count = _select(initial, source, price)
    jv.Receiver(names, head, {}).compile(folder)
    return dict(schema='vw-select-1', classes=len(names), price=price,
                source=source is not None, method=method, changed_rows=changed,
                examples_per_class=count, extrapolation=count is not None and count > 24)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error('Optionen prüfen. --lab und genau ein --price 1 oder 4 erforderlich. Siehe --help.')


def main(args):
    p = _Parser(description=__doc__, allow_abbrev=False,
                epilog='Mit Geber acht Klassen und je Klasse gleich viele gerade Beispiele. '
                       'Geprüft sind 2 bis 24 je Klasse. Nur vertrauenswürdige Pakete verwenden. '
                       'Für Entzug ohne --source in neuem Ziel wiederholen. Alte Dateien bleiben erhalten.')
    p.add_argument('initial', help='Lokaler JV-Unterricht als JSONL')
    p.add_argument('folder', help='Neuer Einsatzordner für head.jo und labels.json')
    p.add_argument('--lab', action='count', required=True, help='Laborversuch ausdrücklich wählen')
    p.add_argument('--price', action='append', required=True, choices=('1', '4'),
                   help='Gewicht eines neuen Fehlers gegenüber einer Reparatur')
    p.add_argument('--source', action='append', default=[], metavar='PAKET',
                   help='Optional ein anonymes JV-Geberpaket. Ohne Geber rein lokal lernen.')
    a = p.parse_args(args)
    if a.lab != 1 or len(a.price) != 1 or len(a.source) > 1:
        p.error('Wiederholte Option')
    result = build(a.initial, a.folder, source=a.source[0] if a.source else None,
                   price=int(a.price[0]), lab=True)
    if result['extrapolation']:
        print('Warnung: Mehr als 24 Beispiele je Klasse liegen außerhalb des KS-Versuchs.',
              file=sys.stderr)
    print(io.wire(result).decode('ascii'))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits. Freien Einsatzordner wählen.') from None
    except InputError as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, ArithmeticError, RecursionError, ImportError, np.linalg.LinAlgError):
        raise SystemExit('Unterricht, Geber, Lernbestand oder Ausgabeziel ungültig.') from None
