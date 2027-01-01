"""Portable, private questioner. No numpy, task text, ground truth or host."""
import json
from pathlib import Path
from vibeweights import growth12 as g, head12 as h

ROOT = Path(__file__).resolve().parent
DIGEST = 'BASIS_HASH'
POINTS = tuple(f'{i:06b}' for i in range(64))


def expand(sparse):
    w = [0]*22
    for j,value in sparse:
        w[j] = value
    return dict(kind='hidden',weights=w[:-1],bias=w[-1])


def load():
    data = (ROOT/'Basis.json').read_bytes()
    if g.sha256(data).hexdigest()!=DIGEST:
        raise ValueError('Gewichtsvorrat verändert')
    return json.loads(data)


def learn(families,ask):
    """Distinguish functions, ignoring duplicates. Only use forks if necessary."""
    features = [h._features(x,'hidden')+[1] for x in POINTS]
    pools = []
    for family in families:
        pool = {}
        for w in family:
            fingerprint = bytes(int(sum(row[j]*value for j,value in w)>0) for row in features)
            pool.setdefault(fingerprint,w)
        pools.append(pool)
    seen = set()
    while True:
        candidates = pools[0].keys() | pools[1].keys()
        if not candidates:
            return None,len(seen),False
        if len(candidates)==1:
            signature = next(iter(candidates))
            cell = expand((pools[0] or pools[1])[signature])
            if bytes(g.infer(cell,x) for x in POINTS)!=signature:
                raise ValueError('different inference')
            return cell,len(seen),not pools[0]
        # If all parents agree, test that consensus against the larger family.
        focus = pools[0] if len(pools[0])>1 else candidates
        balance = [abs(2*sum(col)-len(focus)) for col in zip(*focus)]
        i = balance.index(min(balance))
        if i in seen:
            raise ValueError('repeated prompt')
        y = ask(POINTS[i])
        if y is None:
            return None,len(seen),False
        if type(y) is not int or y not in (0,1):
            raise ValueError('one bit required')
        seen.add(i)
        pools = [{sig:w for sig,w in pool.items() if sig[i]==y} for pool in pools]


def prompt(x):
    while True:
        try:
            answer = input('Gilt deine Regel für '+x+'? [1/0, Enter bricht ab] ').strip().lower()
        except EOFError:
            return None
        if not answer:
            return None
        if answer in ('ja','1','nein','0'):
            return int(answer in ('ja','1'))


def lesson(old):
    print('Denke dir eine Regel aus. Reihenfolge Rot Blau Grün Gelb Weiß Schwarz.')
    cell,n,split = learn(load(),prompt)
    if cell is None:
        print('Abbruch oder Widerspruch. Bisheriger Kopf bleibt erhalten.')
        return old
    print('Eigener Kopf nach',n,'Antworten.', 'Verzweigt und verdichtet.' if split else 'Einzelkopf.')
    print('Nur innerhalb des Gewichtsvorrats eindeutig. Mit neuen Beispielen gegenprüfen.')
    return cell
