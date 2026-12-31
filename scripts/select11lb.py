"""Laborwahl für beliebig viele lokale Klassen mit optionalem JV-Angebot."""
import argparse
from dataclasses import replace
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    sys.path[:0] = [str(ROOT/'src'), str(ROOT)]

import numpy as np
from vibeweights import deploy11jv as io
from vibeweights import transfer11jv as jv


def context(state, bank):
    """Keep the original KR design. Bound integer aggregates by actual norm products."""
    from scripts import strategy11kr as kr
    n, m, d = state.lessons.shape
    if d*32768**2*n*n < 2**53:
        return kr.prepare(state.lessons, state, bank)
    jy = kr.kl.jy
    # Each dot product is exact under the JU bound. Sums are Python integers
    # here, so only the final conversion into the KR design needs a guard.
    ids = jy.assigned(state.own, bank, state.cutoff)
    scores = jy.ju.products(state.own, bank)
    ordered = np.sort(scores,axis=1)
    first, second = ordered[:,-1], ordered[:,-2]
    tied = scores == scores.max(axis=0)
    mutual = tied & (tied.sum(axis=0)==1) & (scores==first[:,None]) & (first>second)[:,None]
    return [m, int(mutual.sum()), sum(map(int,first)), int(first.max()),
            sum(map(int,first-second)), sum(map(int,scores.flat)), int((ids>=0).sum())]


def balanced(examples, bank, policy, price, model=None):
    """Keep KR coefficients and standardization, recompute ratios at target size."""
    from scripts import strategy11kr as kr
    state = kr.kl.jy.Local.fit(examples)
    x = context(state, bank)
    choice = replace(policy, classes=len(state.own)).choose([x], price)[0]
    method = kr.METHODS[choice]
    if method == 'kd' and model is None:
        kd = kr.kl.kd
        model = kd.load(kd.ARCHIVE/'kd_fit.json')
    return state.own, kr.compile_one(method, examples, state, bank, model), method


def rectangular(local, bank, price):
    """Price KN out-of-fold evidence. Abstain on ties with zero and unsupported rows."""
    from vibeweights import transfer11kn as kn
    report, weights = kn.estimate(local, {'source':bank})
    head = local.own.copy()
    for entry in report['proposals']:
        scores = [r - price*h for r,h in entry['effects']]
        level = kn.jy.LEVELS[scores.index(max(scores))]
        if level:
            i = entry['target']
            add = weights[entry['row']].astype(np.int64)
            head[i] = kn.jy.ju.unit((4*head[i].astype(np.int64)+level*add)[None])[0]
    return head


def _select(path, packet, price):
    from scripts import live11ko as ko
    from vibeweights import transfer11kn as kn
    bank = jv.unpack(io.unseal(Path(packet).read_bytes(), jv.SOURCE))
    order = sorted(range(len(bank)), key=lambda i: bank[i].astype('<i4').tobytes())
    bank = bank[order]
    records = ko._read(path, set())
    names = io.classes(sorted({name for _,name in records}))
    counts = dict.fromkeys(names, 0)
    for _, name in records:
        counts[name] += 1
    low, high = min(counts.values()), max(counts.values())
    if low < 2:
        raise ValueError('at least two lessons per class required for comparison')
    original = jv.train(path)[1]
    if jv.identity(bank) == jv.identity(original):
        raise ValueError('copy of local model')
    keys = {x.astype('<i4').tobytes() for x in bank}
    isolated = len(keys) == len(bank) and keys.isdisjoint(x.astype('<i4').tobytes() for x in original)
    # Cauchy bound from the JV norm contract, including its rounding allowance.
    exact = (32768 + np.ceil(np.sqrt(bank.shape[1])/2))**2 * len(names)**2 < 2**53
    if low == high and not low % 2 and len(bank) == len(names) and isolated and exact:
        from scripts import holdout11ks as ks, select11ku as ku
        policy = ks.policies(ku.HISTORY.read_bytes())['learned']
        examples = ko._sort(ko._group(records,names))
        own, head, method = balanced(examples, bank, policy, price)
        route = 'kr'
    else:
        local = kn.Local.train(path)
        own = local.own
        head = rectangular(local, bank, price)
        method, route = 'paired', 'kn'
    if not np.array_equal(own,original):
        raise ArithmeticError('different local reference')
    return names, head, dict(route=route, method=method, donor_rows=len(bank),
                            changed_rows=int(np.any(head!=original,axis=1).sum()),
                            minimum=low, maximum=high,
                            extrapolation=route=='kr' and (len(names)!=8 or high>24))


def build(initial, folder, *, source=None, price, lab):
    if lab is not True or type(price) is not int or price not in (1,4):
        raise ValueError('explicit laboratory and price required')
    if Path(folder).exists() or Path(folder).is_symlink():
        raise FileExistsError
    if source is None:
        names, head = jv.train(initial)
        report = dict(route='local',method='own',donor_rows=0,changed_rows=0,extrapolation=False)
    else:
        with TemporaryDirectory() as work:
            snapshot = Path(work)/'input'
            snapshot.write_bytes(Path(initial).read_bytes())
            names, head, report = _select(snapshot,source,price)
    jv.Receiver(names,head,{}).compile(folder)
    return dict(schema='vw-lab-2', classes=len(names), price=price, **report)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error('Optionen prüfen. --lab und genau ein --price 1 oder 4 erforderlich.')


def main(args):
    p = _Parser(description=__doc__, allow_abbrev=False,
                epilog='Mit Geber mindestens zwei Beispiele je Klasse. Bei gleicher gerader '
                       'Unterrichtsmenge und gleich großen, kopiefreien Köpfen gilt KR. '
                       'Sonst KN mit lokalen Gegenproben. Ohne --source rein lokaler Neubau. '
                       'Nur vertrauenswürdige Pakete verwenden. Frühere Dateien bleiben erhalten.')
    p.add_argument('initial',help='Lokaler JV-Unterricht als JSONL')
    p.add_argument('folder',help='Neuer Zielordner')
    p.add_argument('--lab',action='count',required=True)
    p.add_argument('--price',action='append',choices=('1','4'),required=True)
    p.add_argument('--source',action='append',default=[],metavar='PAKET')
    a = p.parse_args(args)
    if a.lab != 1 or len(a.price) != 1 or len(a.source)>1:
        p.error('repeated argument')
    result = build(a.initial,a.folder,source=a.source[0] if a.source else None,
                   price=int(a.price[0]),lab=True)
    if result['extrapolation']:
        print('Hinweis: KR wird außerhalb der ursprünglichen acht Klassen oder Lehrmenge erprobt.',
              file=sys.stderr)
    print(io.wire(result).decode('ascii'))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except FileExistsError:
        raise SystemExit('Ziel existiert. Freien Ordner wählen.') from None
    except (OSError,ValueError,ArithmeticError,ImportError,RecursionError,np.linalg.LinAlgError):
        raise SystemExit('Unterricht, Geber, Lernbestand oder Ziel ungültig.') from None
