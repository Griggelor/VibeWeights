"""Portable replay of reviewed weight offers. No teacher or answer key."""
from pathlib import Path
import json
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import growth12 as g
import private_lesson as pl

MODELS = ('qwen','phi','granite','gemma')
NAMES = ('Rot an', 'Blau aus', 'Grün und Gelb an', 'Weiß oder Schwarz an',
         'Rot und Grün verschieden', 'Bei Gelb an zählt Blau, sonst Schwarz',
         'Mindestens zwei von Rot, Blau und Weiß an', 'Rot und zusätzlich Grün oder Weiß an')
SHA = 'ARCHIVE_HASH'
STAGES = 'LEARNING_HASH'


def apply(ledger,enabled):
    return g.withdraw(ledger,set(MODELS)-set(enabled))


def show(active):
    for i,desc in enumerate(NAMES):
        r = active.get('t'+str(i))
        status = 'offen'
        if r:
            status = r['source']+' / '+r['method']
            if 'hits' in r:
                status += f" / {r['hits']} von 8"
        print(f'{i}  {desc:45}  {status}')
    print('Köpfe',len(active),'| aktive Koeffizienten',sum(g.size(r['cell']) for r in active.values()))


def main():
    ledger = g.restore((ROOT/'ledger.json').read_bytes(),SHA)
    data = (ROOT/'Lernwege.json').read_bytes()
    if g.sha256(data).hexdigest()!=STAGES:
        raise ValueError('Lernwege verändert')
    paths = json.loads(data)
    mode = 'alle'
    enabled = set(MODELS)
    active = apply(ledger,enabled)
    if g.detach(active)!=json.loads((ROOT/'student.json').read_bytes()):
        raise ValueError('Abweichender Lernstand')
    print('VibeWeights PT12N   |   vier Wirte   |   offline')
    print('Pro Kopf stehen rechts Herkunft, Verfahren und Kontrolltreffer.')
    show(active)
    print('Bitfolge für Rot Blau Grün Gelb Weiß Schwarz. 1 bedeutet an.')
    print('Lernstände   wachstum 1 bis wachstum 4   |   gemeinsam')
    print('Befehle   101100   |   stufe 1   |   ohne phi   |   alle   |   status   |   Enter beendet')
    print('teilen   |   lernen   |   speichern   |   laden   |   eigener Kopf zusätzlich zur Ansicht')
    own = None
    private = ROOT/'MeinKopf.json'
    while True:
        try:
            line = input().strip().lower()
        except EOFError:
            break
        if not line:
            break
        if line=='lernen':
            own = pl.lesson(own)
            continue
        if line in ('speichern','laden'):
            try:
                if line=='speichern':
                    if own is None:
                        print('Noch kein eigener Kopf.')
                        continue
                    with private.open('xb') as f:
                        f.write(g.encode(own))
                    print('MeinKopf.json gespeichert.')
                else:
                    with private.open('rb') as f:
                        data = f.read(2049)
                    if len(data)>2048:
                        raise ValueError('too large')
                    candidate = json.loads(data)
                    if not pl.h.valid(candidate):
                        raise ValueError('invalid')
                    own = candidate
                    print('Eigener Kopf geladen.')
            except FileExistsError:
                print('MeinKopf.json existiert bereits. Bitte zuerst umbenennen.')
            except (OSError,ValueError,RecursionError,OverflowError):
                print('Dateifehler. Bisheriger Kopf bleibt erhalten.')
            continue
        if len(line)==6 and set(line)<=set('01'):
            for i,desc in enumerate(NAMES):
                cell = active.get('t'+str(i),{}).get('cell')
                answer = g.infer(cell,line)
                print(f'{i}  {desc:45}  '+{1:'ja',0:'nein',None:'offen'}[answer])
            if own is not None:
                print('8  Meine Regel', 'ja' if g.infer(own,line) else 'nein')
            continue
        if line=='status':
            print('Ansicht',mode)
            show(active)
            continue
        if line in paths:
            mode = line
            origin = ' + '.join(MODELS[:int(line[-1])] if line.startswith('wachstum') else MODELS)
            active = {t:dict(cell=w,method=line,source=origin) for t,w in paths[line].items() if w}
            print('Lernstand',mode,'mit aktiven Rückfragen')
            show(active)
            continue
        if line=='alle':
            enabled = set(MODELS)
        elif line in {'stufe '+str(i) for i in range(5)}:
            enabled = set(MODELS[:int(line[-1])])
        elif line in {'ohne '+s for s in MODELS}:
            if mode in paths:
                print('Entzug gilt für die Kopfauswahl. Zuerst alle oder stufe 1 bis 4 wählen.')
                continue
            enabled.discard(line.split()[1])
        else:
            print('Erwartet werden sechs Bits oder ein Befehl aus der Liste.')
            continue
        mode = 'Kopfauswahl '+', '.join(k for k in MODELS if k in enabled)
        active = apply(ledger,enabled)
        print('Aktive Quellen',', '.join(k for k in MODELS if k in enabled) or 'keine')
        show(active)


if __name__=='__main__':
    main()
