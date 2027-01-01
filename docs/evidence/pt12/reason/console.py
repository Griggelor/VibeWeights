"""Portable PT12M lab. No built-in answer to any of the questions."""
import json
import struct
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import practice12 as p, reason12 as r, guard12 as g, compose12 as c, carry12


def load():
    raw = json.loads((ROOT/'Schueler.json').read_bytes())
    raw['cells']['U'] = list(struct.unpack('bbb',(ROOT/'Uebertrag.bin').read_bytes()))
    if raw.get('digest')!=r.fingerprint(raw['cells']):
        raise ValueError('Prüfsumme der Gewichte stimmt nicht')
    if set(raw['cells'])!={'A','B','vorher','D','U'} or not c.valid(raw['cells']['D']) or not all(
            raw['cells'][k] is not None and r.valid(raw['cells'][k]) for k in ('A','B','vorher')):
        raise ValueError('Kein gültiger Lernstand')
    return raw['cells']


def feedback(a,b,y):
    while True:
        answer = input(f'Gilt C({a}, {b}) = {y}?  [j/n, Enter für Abbruch] ').lower().strip()
        if not answer:
            raise InterruptedError
        if answer in ('j','n'):
            return answer=='j'


def manual(cells):
    print('Denke dir eine feste Regel aus, etwa die erste Zahl plus dreimal die zweite.')
    print('Nach der Suche folgen bis zu acht Gegenproben. Enter bricht ab.')
    def review(a,b,y):
        print('Gegenprobe')
        return feedback(a,b,y)
    trial = g.teach(cells.get('C'),[],feedback,review=review,portable=True)
    if trial['status']!='accepted':
        print('Keine Übernahme. Regel nicht eindeutig oder Kontrolle fehlgeschlagen.')
        return
    cells['C'] = trial['cell']
    cells['widths'] = set()  # Admission examples never count as first-use checks.
    print('C gilt versuchsweise bis zum Beenden. Eingabe zum Beispiel C 12050 99')
    print('Bei jeder erstmals verwendeten Stellenzahl folgen drei Stichproben.')


def transfer(cells):
    data = json.loads((ROOT/'Transfer.json').read_bytes())
    bits = iter(data['bits'])
    def confirm(a,b,y):
        vote = next(bits)
        print(f'D({a}, {b}) = {y}? ', 'ja' if vote else 'nein')
        return vote
    trial = g.compose(data['rows'],confirm,review=confirm,focused=True,seed=data['seed'])
    if (r.fingerprint(trial)!=data['trace'] or trial['cell']!=cells['D']
            or next(bits,None) is not None):
        raise ValueError('Abweichender Verlauf der Übertragung')
    print('Wirtsantworten',len(data['rows']),'Rückfragen',len(trial['trace']),
          'Kontrollen',len(trial['checks']))
    print('Gelernte Verknüpfung',trial['cell']['expression'])


def teach(cells):
    lesson = json.loads((ROOT/'Unterricht.json').read_bytes())
    replies = iter(lesson['bits'])
    def feedback(a,b,y):
        ok = next(replies)
        print(f'B({a}, {b}) = {y}?  ', 'ja' if ok else 'nein')
        return ok
    trial = p.practice(cells['vorher'],lesson['experience'],feedback,seed=lesson['seed'],portable=True)
    if r.fingerprint(trial)!=lesson['trace'] or trial['trace'][-1]['cell']!=cells['B']:
        raise ValueError('Abweichender Lernverlauf')
    print('Kandidaten',trial['count'],'→',' → '.join(str(t['remaining']) for t in trial['trace']))
    print('Anfang',trial['initial']['linear'],'  |  Endstand',trial['trace'][-1]['cell']['linear'])


def main():
    cells = load()
    print('VibeWeights PT12M   |   ohne Qwen3   |   lokal')
    print('A 99999 1     für a + b')
    print('B 12345 678   für 3 mal a + b, Vergleich vor und nach den Rückfragen')
    print('demo          wiederholt das Lernen mit sechs gespeicherten Ja/Nein-Urteilen')
    print('transfer      wiederholt das Lernen aus ganzen Qwen3-Antworten und Kontrollurteilen')
    print('D 12345 678   fragt die daraus gelernte Verknüpfung ab')
    print('U 4 5 1       fragt das verdichtete Neuron nach dem nächsten Übertrag')
    print('lernen        du unterrichtest eine eigene Regel C')
    print('Nur nichtnegative ganze Zahlen ohne führende Nullen. Enter beendet den Versuch.')
    for line in sys.stdin:
        line = line.strip()
        if not line:
            break
        if line.lower() in ('demo','lernen','transfer'):
            try:
                {'demo':teach,'lernen':manual,'transfer':transfer}[line.lower()](cells)
            except (InterruptedError, EOFError):
                print('Abgebrochen. Bisheriger Stand bleibt bestehen.')
            except FileNotFoundError:
                print('Unterrichtsdaten fehlen. Die gelernten Regeln bleiben verfügbar.')
            continue
        parts = line.upper().split()
        if len(parts)==4 and parts[0]=='U':
            if all(len(x)==1 and x in '0123456789' for x in parts[1:3]) and parts[3] in ('0','1'):
                print('U',carry12.predict(cells['U'],*map(int,parts[1:])))
            else:
                print('Zwei einzelne Ziffern und 0 oder 1 als Eingang nötig.')
            continue
        if len(parts)!=3 or parts[0] not in ('A','B','C','D') or parts[0] not in cells:
            print('Bitte eine Regel und zwei ganze Zahlen eingeben.')
            continue
        name,a,b = parts
        value = (c.predict if name=='D' else r.predict)(cells[name],a,b)
        if name=='C' and value is not None:
            width = max(len(a),len(b))
            try:
                if not g.extend(cells[name],width,cells['widths'],feedback):
                    print('C bleibt für diese Länge ungeprüft. Keine Ausgabe.')
                    continue
            except (InterruptedError, EOFError):
                print('Abgebrochen. Keine Ausgabe.')
                continue
            if width not in cells['widths']:
                print('Drei Stichproben bestätigt. Weitere Fehler bleiben möglich.')
            cells['widths'].add(width)
        if name=='B':
            print('Vorher',r.predict(cells['vorher'],a,b) or '?','  |  Nachher',value or '?')
        else:
            print(name,value or '?')


if __name__=='__main__':
    main()
