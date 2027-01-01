"""Portable PT12K lab. No built-in answer to any of the questions."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import practice12 as p, reason12 as r


def load():
    raw = json.loads((ROOT/'Schueler.json').read_bytes())
    if raw.get('digest')!=r.fingerprint(raw['cells']):
        raise ValueError('Prüfsumme der Gewichte stimmt nicht')
    if set(raw['cells'])!={'A','B','vorher'} or not all(
            c is not None and r.valid(c) for c in raw['cells'].values()):
        raise ValueError('Kein gültiger Lernstand')
    return raw['cells']


def teach(cells,manual=False):
    if manual:
        def feedback(a,b,y):
            while True:
                answer = input(f'Gilt C({a}, {b}) = {y}?  [j/n, Enter für Abbruch] ').lower().strip()
                if not answer:
                    raise InterruptedError
                if answer in ('j','n'):
                    return answer=='j'
        print('Denke dir eine feste Regel für C aus, zum Beispiel die erste Zahl plus dreimal die zweite.')
        print('Bitte nur mit j oder n bewerten. Falsche Urteile können die richtige Regel ausschließen.')
        trial = p.practice(None,[],feedback,portable=True,budget=80)
        if not trial['trace']:
            raise ValueError('Keine Prüfung möglich')
        step = trial['trace'][-1]
        cells['C'] = step['cell']
        print('Verbliebene Kandidaten',step['remaining'],'  |  aktueller Vorschlag',cells['C'])
        print('C gilt versuchsweise bis zum Beenden. Eingabe zum Beispiel C 123 987')
        return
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
    print('VibeWeights PT12K   |   ohne Qwen3   |   lokal')
    print('A 99999 1     für a + b')
    print('B 12345 678   für 3 mal a + b, Vergleich vor und nach den Rückfragen')
    print('demo          wiederholt das Lernen mit sechs gespeicherten Ja/Nein-Urteilen')
    print('lernen        du unterrichtest eine eigene Regel C')
    print('Nur nichtnegative ganze Zahlen ohne führende Nullen. Enter beendet den Versuch.')
    for line in sys.stdin:
        line = line.strip()
        if not line:
            break
        if line.lower() in ('demo','lernen'):
            try:
                teach(cells,line.lower()=='lernen')
            except InterruptedError:
                print('Abgebrochen. Bisheriger Stand bleibt bestehen.')
            continue
        parts = line.upper().split()
        if len(parts)!=3 or parts[0] not in ('A','B','C') or parts[0] not in cells:
            print('Bitte eine Regel und zwei ganze Zahlen eingeben.')
            continue
        name,a,b = parts
        value = r.predict(cells[name],a,b)
        if name=='B':
            print('Vorher',r.predict(cells['vorher'],a,b) or '?','  |  Nachher',value or '?')
        else:
            print(name,value or '?')


if __name__=='__main__':
    main()
