"""KG-Labor: Aus früherem Unterricht und neuen Lektionen einen eigenen JV-Einsatzkopf bilden."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path[:0] = [str(ROOT/'src'), str(ROOT)]

import numpy as np

from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv
from vibeweights.intent11jo import ridge, unit


class InputError(ValueError):
    """Fixed messages only. Raw lessons, labels and user paths are private."""


def split_lessons(initial, extra):
    seen = set()

    def read(path, phase):
        try:
            records = io.read(path, training=True)
        except (ValueError, RecursionError, OSError):
            raise InputError(f'{phase} ist keine lesbare JV-Unterrichtsdatei.') from None
        groups = {}
        for vector, label in records:
            key = vector.astype('<i2').tobytes()
            if key in seen:
                raise InputError('Mehrfacher JO-Merkmalsvektor im alten oder neuen Unterricht.')
            seen.add(key)
            groups.setdefault(label, []).append(vector)
        if len(groups) < 2:
            raise InputError(f'{phase} benötigt mindestens zwei Klassen.')
        sizes = {len(group) for group in groups.values()}
        if len(sizes) != 1 or next(iter(sizes)) % 2:
            raise InputError(f'{phase} benötigt pro Klasse gleich viele Beispiele in gerader Anzahl.')
        names = sorted(groups)
        rows = [sorted(groups[k], key=lambda v:v.astype('<i2').tobytes()) for k in names]
        return names, np.stack(rows)

    names, start = read(initial, 'Erstunterricht')
    later_names, later = read(extra, 'Folgeunterricht')
    if names != later_names:
        raise InputError('Die beiden lokalen Klassenlisten unterscheiden sich.')
    return names, start, later


def packages(paths, count):
    if len(paths) > 2:
        raise InputError('KG prüft höchstens zwei Geber gleichzeitig.')
    banks = []
    keys = []
    for path in paths:
        try:
            rows = jv.unpack(io.unseal(Path(path).read_bytes(), jv.SOURCE))
        except (ValueError, OSError, RecursionError):
            raise InputError('Kein lesbares anonymes JV-Geberpaket.') from None
        if len(rows) != count:
            raise InputError('Geber und Empfänger benötigen dieselbe Klassenzahl.')
        canonical = jv.unpack(jv.payload(rows, anonymous=True)).astype(np.int64)
        key = jv.identity(canonical)
        if key in keys:
            raise InputError('Identische Geberpakete dürfen nur einmal eingehen.')
        keys.append(key)
        banks.append(canonical)
    return keys, banks


def build(initial, extra, folder, sources, *, lab):
    if lab is not True:
        raise InputError('Laborwahl --lab erforderlich.')
    if Path(folder).exists():
        raise FileExistsError
    names, start, later = split_lessons(initial, extra)
    keys, banks = packages(sources, len(names))
    from scripts import assess11kd
    from vibeweights import pair11kg as kg
    model = assess11kd.load(assess11kd.ARCHIVE/'kd_fit.json')
    own = kg.rebuild(model, start, later, [])
    if banks:
        local = {jv.identity(own), jv.identity(unit(ridge(start))), jv.identity(unit(ridge(later)))}
        if local.intersection(keys):
            raise InputError('Kopie des eigenen Unterrichts als Geber erkannt.')
    report = dict(classes=len(names), initial_per_class=start.shape[1], extra_per_class=later.shape[1])
    if len(banks) == 2:
        result = kg.learn(model, start, later, banks)
        final = result.head()
        choices = result.selected['kg']
        # The table is indexed in delivery order, presentation follows KG tie order.
        effects = result.effects[kg.SIZE*choices[0]+choices[1]]
        report.update(path='pair', sources=[keys[i] for i in result.order],
                      policy=[kg.ACTIONS[choices[i]] for i in result.order],
                      extra_fixed=effects[0], extra_lost=effects[1])
    else:
        final = kg.rebuild(model, start, later, banks) if banks else own
        report.update(path='single' if banks else 'local', sources=keys)
    report.update(changed_rows=int(np.any(final != own, axis=1).sum()),
                  head=io.digest(io.JO['pack'](final)))
    jv.Receiver(names, final, {}).compile(folder)
    return report


def main(args):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
        epilog=('Je Datei gleich viele Beispiele pro Klasse in gerader Anzahl. '
                'Nur vertrauenswürdige Quellen verwenden. Für den Entzug in einem neuen Ordner '
                'ohne die zu entfernenden Quellen neu ausführen. Alte Dateien bleiben erhalten.'))
    parser.add_argument('initial', help='Erstunterricht als JV-JSONL')
    parser.add_argument('extra', help='Ausschließlich neue Beispiele für dieselben Klassen als JV-JSONL')
    parser.add_argument('folder', help='Neuer Einsatzordner für head.jo und labels.json')
    parser.add_argument('--source', action='append', default=[], metavar='PAKET',
                        help='Anonymes JV-Paket gleicher Klassenzahl, bis zu zweimal angeben')
    parser.add_argument('--lab', action='store_true', required=True,
                        help='Experimentelle Übernahme mit möglicher Fehlzuordnung ausdrücklich wählen')
    a = parser.parse_args(args)
    result = build(a.initial, a.extra, a.folder, a.source, lab=a.lab)
    print(io.wire(result).decode('ascii'))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert bereits. Freien Einsatzordner wählen.') from None
    except InputError as error:
        raise SystemExit(str(error)) from None
    except (OSError, ValueError, ArithmeticError, RecursionError):
        raise SystemExit('Unterricht, Geber, KD-Modell oder Ausgabeziel ungültig.') from None
