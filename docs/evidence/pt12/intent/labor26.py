"""Offline-Labor für vorhandene und interaktiv erlernte Köpfe."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from vibeweights import explore12 as e, intent12 as l, clarify12 as c
import reach

SAMPLES = {
    'zahl': [('2', '3'), ('5', '1'), ('1', '4'), ('3', '7'), ('6', '2'), ('4', '5')],
    'wort': [('apfel', 'birne'), ('sonne', 'mond'), ('haus', 'garten'),
             ('vogel', 'baum'), ('wasser', 'stein'), ('blume', 'gras')],
}
TESTS = {'zahl': [('7', '4'), ('2', '9')],
         'wort': [('feder', 'wolke'), ('insel', 'meer')]}


def validiere(modelle):
    if type(modelle) is not list:
        raise ValueError('Modellliste erwartet')
    for modell in modelle:
        if type(modell) is not list or len(modell) != 3:
            raise ValueError('Ungültiger Kopf')
        if modell[0] == 'number':
            e.infer(modell, ('2', '3'))
        elif modell[0] == 'word':
            e.infer(modell, ('abc', 'def'))
        else:
            raise ValueError('Unbekannter Kopftyp')
    return modelle


def beschreibung(m):
    typ, art, parameter = m
    if art == 'sum':
        return 'Zahl Gewichte für 1 a b a² ab b² ' + ' '.join(map(str, parameter))
    if art == 'splice':
        namen = {'all': 'ganz', 'first1': 'Anfang 1', 'first2': 'Anfang 2',
                 'first3': 'Anfang 3', 'last1': 'Ende 1', 'last2': 'Ende 2',
                 'last3': 'Ende 3', 'drop_first': 'ohne erstes Zeichen',
                 'drop_last': 'ohne letztes Zeichen'}
        return 'Wort ' + ' plus '.join(
            quelle + ' ' + namen[teil] + (' umgekehrt' if umkehr else '')
            for quelle, teil, umkehr in parameter)
    namen = {'value': 'Zahl nach Größe', 'length': 'Wort nach Länge',
             'lexical': 'Wort nach alphabetischer Ordnung'}
    auswahl = 'größeren' if parameter == 0 else 'kleineren'
    return namen[art] + ' wähle den ' + auswahl + ' Wert, bei Gleichstand Eingabe ' + str(parameter + 1)


def eingabe(prompt):
    text = input(prompt).strip()
    if text.lower() == 'abbruch':
        raise InterruptedError
    return text


def lernen(bank, typ):
    def frage(paar):
        while True:
            antwort = eingabe('Dein Ergebnis für ' + ' und '.join(paar) + ' oder abbruch ')
            if typ == 'zahl':
                gueltig = bool(antwort) and antwort.isascii() and antwort.isdigit() and len(antwort) <= 12
            else:
                gueltig = bool(antwort) and antwort.isascii() and antwort.isalpha()
            if gueltig:
                return antwort
            print('Bitte ein gültiges Ergebnis eingeben')

    modell, _, status = e.explore(bank, SAMPLES[typ], frage, additional=4, policy='fixed')
    if modell is None:
        print({'known': 'Ein vorhandener Kopf passt zu den ersten Beispielen',
               'duplicate': 'Dieser Kopf ist bereits vorhanden',
               'unexplained': 'Keine passende Funktion gefunden'}.get(status, 'Keine Funktion gefunden'))
        return
    print('Vorschlag ' + beschreibung(modell))
    for paar in TESTS[typ]:
        ergebnis = e.infer(modell, paar)
        while True:
            antwort = eingabe('Für ' + ' und '.join(paar) + ' vermute ich ' + ergebnis + ' stimmt das ja oder nein ')
            if antwort.lower() in ('ja', 'nein'):
                break
            print('Bitte ja oder nein eingeben')
        if antwort.lower() != 'ja':
            print('Nicht übernommen')
            return
    bank.append(modell)
    print('Kopf übernommen')


def suche(bank,typ):
    kandidaten = [(i,m) for i,m in enumerate(bank,1)
                  if m[0]==('number' if typ=='zahl' else 'word')]
    paare = list(SAMPLES[typ])
    for _ in range(2):
        x = e.distinguish([m for _,m in kandidaten],paare,[])
        paare.remove(x)
        antwort = eingabe('Welches Ergebnis erwartest du für ' + ' und '.join(x) + '? ')
        kandidaten = [(i,m) for i,m in kandidaten if e.infer(m,x)==antwort and antwort]
        if len(kandidaten)<=1:
            break
    if len(kandidaten)==1:
        print('Passender Kopf',kandidaten[0][0],beschreibung(kandidaten[0][1]))
    else:
        print('Kein eindeutiger Kopf')


def bestaetige(paar,wert):
    while True:
        antwort = eingabe(f'Ergibt {paar[0]} und {paar[1]} den Wert {wert}? ja/nein/? ').lower()
        if antwort in ('ja','nein','?'):
            return {'ja':True,'nein':False,'?':None}[antwort]


def befrage(bank,head,teile):
    x = tuple(teile[1:3])
    e.kind(x)
    models = {e.digest(m):m for m in bank}
    student = (models,head)
    if teile[0]=='schnell':
        ident = c.identify(bank,x,lambda p:eingabe(f'Beispiel für {p[0]} und {p[1]}? '),bestaetige)
    else:
        ident,_ = reach.dialogue(student,x,bestaetige,limit=5,extra=1,target=True)
    if ident:
        m = models[ident]
        print('Vorschlag Kopf',bank.index(m)+1,'ergibt',e.infer(m,x))
        print(beschreibung(m))
    else:
        print('Offen. Bei Bedarf mit lernen zahl oder lernen wort unterrichten.')


def main():
    try:
        models,head = l.load((ROOT/'student.json').read_bytes().strip())
        start = validiere(list(models.values()))
    except (OSError, ValueError, TypeError, KeyError) as fehler:
        print('Startmodelle konnten nicht geladen werden ' + type(fehler).__name__)
        return 1
    bank = list(start)
    print('VibeWeights PT12N26   |   privates Lernlabor   |   offline')
    print('frage 8 6   |   schnell apfel birne   |   abbruch beendet eine Rückfrage')
    print('Ein Vorschlag kann falsch sein. Prüfe die Regel. Hilfe in Anleitung.txt.')
    print('liste   |   1 7 6   |   suche zahl   |   suche wort')
    print('lernen zahl   |   lernen wort   |   speichern   |   laden   |   ende')
    while True:
        try:
            befehl = eingabe('> ').split()
            if not befehl:
                continue
            if befehl == ['ende']:
                return 0
            if befehl == ['liste']:
                for index, modell in enumerate(bank, 1):
                    print(str(index) + ' ' + beschreibung(modell))
            elif len(befehl)==3 and befehl[0] in ('frage','schnell'):
                befrage(bank,head,befehl)
            elif len(befehl) == 2 and befehl[0] == 'suche' and befehl[1] in SAMPLES:
                suche(bank,befehl[1])
            elif len(befehl) == 2 and befehl[0] == 'lernen' and befehl[1] in SAMPLES:
                lernen(bank, befehl[1])
            elif befehl == ['speichern']:
                if len(bank)==len(start):
                    print('Noch kein eigener Kopf')
                    continue
                with (ROOT / 'MeineModelle.json').open('x', encoding='utf-8') as datei:
                    json.dump(bank[len(start):], datei, ensure_ascii=False)
                    datei.write('\n')
                print('Eigene Modelle gespeichert')
            elif befehl == ['laden']:
                with (ROOT / 'MeineModelle.json').open(encoding='utf-8') as datei:
                    modelle = validiere(json.load(datei))
                anzahl = 0
                for modell in modelle:
                    if modell not in bank:
                        bank.append(modell)
                        anzahl += 1
                print(str(anzahl) + ' eigene Modelle geladen')
            elif len(befehl) == 3 and befehl[0].isascii() and befehl[0].isdigit():
                index = int(befehl[0])
                if not 1 <= index <= len(bank):
                    print('Unbekannter Kopf')
                else:
                    print('Ergebnis ' + e.infer(bank[index - 1], tuple(befehl[1:])))
            else:
                print('Befehl nicht erkannt')
        except InterruptedError:
            print('Abgebrochen')
        except (EOFError, KeyboardInterrupt):
            print('\nBeendet')
            return 0
        except FileExistsError:
            print('MeineModelle.json existiert bereits und bleibt unverändert')
        except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
            print('Eingabe oder Datei ungültig')


if __name__ == '__main__':
    raise SystemExit(main())
