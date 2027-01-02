"""PT12N34. Separate scoped arithmetic task and the original N26 laboratory."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import scope12 as s, intent12 as l, explore12 as e

LEVELS = (32,128,512,1024,2048,4096)
FILE = ROOT/'Spezialist.json'


def number(raw):
    if not raw.isascii() or not raw.isdigit() or not 1<=len(raw)<=12 or int(raw)<1:
        raise ValueError('positive Zahl mit bis zu zwölf Stellen erwartet')
    return int(raw)


def prompt(text):
    reply = input(text).strip().lower()
    if reply=='abbruch':
        raise InterruptedError
    return reply


def full(x):
    while True:
        reply = prompt(f'Welches Ergebnis haben {x[0]} und {x[1]}? ')
        if reply.removeprefix('-').isascii() and reply.removeprefix('-').isdigit() and len(reply)<=36:
            return int(reply)
        print('Bitte eine ganze Zahl eingeben.')


def judge(x,y):
    while True:
        reply = prompt(f'Ergibt {x[0]} mit {x[1]} den Wert {y}? ja/nein/? ')
        if reply in ('ja','nein','?'):
            return {'ja':True,'nein':False,'?':None}[reply]


def describe(model):
    m = model.expert
    if not m:
        return 'nur Grundkopf'
    name = 'a' if m.axis==0 else 'b'
    other = 'b' if m.axis==0 else 'a'
    correction = str(m.weight)
    if m.mode=='bulk':
        correction += f' * ({name} // {m.low})'
    if m.mode!='flat':
        correction += f' * {other}'
    return f'{m.low} <= {name} <= {m.high} | Korrektur {correction}'


def train(parent,answer,verify,levels):
    learner = s.Apprentice(parent)
    for limit in levels:
        for _ in range(4):
            x = s.choose(limit,learner.history,learner.blocked)
            y = answer(x)
            learner.offer(x,y)
        for token,x,y in learner.propose(limit,bounded='cautious'):
            accepted = learner.reply(token,verify(x,y))
        message = 'bestätigt' if accepted else 'verworfen, bisheriger Stand'
        print(f'Bis {limit} | {message} | {describe(learner.model)}')
    return learner.model


def predict(parent,model,x):
    base = s.parent_value(parent,x)
    if max(x)>model.reach:
        print(f'Außerhalb des geprüften Bereichs. Nur Grundwert {base}.')
        return
    guess = model.predict(parent,x)
    print(f'Grundwert {base} | Korrektur {guess-base} | Vorschlag {guess}')


def main():
    try:
        models,_ = l.load((ROOT/'student.json').read_bytes().strip())
        parent = list(models.values())[1]
        if parent!=e.seed()[1]:
            raise ValueError('anderer Grundkopf')
    except (OSError,ValueError,TypeError,KeyError,IndexError):
        print('Grundmodell konnte nicht geladen werden.')
        return 1
    model = s.Apprentice(parent).model
    print('VibeWeights PT12N34 | Bereichslernen | offline')
    print('demo 50 | test 125 7 | status | lernen 128 | speichern | laden | labor | ende')
    print('Jede Lektion beginnt beim Grundkopf. Abbruch erhält den bisherigen Stand.')
    print('Alle Vorschläge sind experimentell. Anleitung.txt erklärt die Grenzen.')
    while True:
        try:
            cmd = prompt('> ').split()
            if not cmd:
                continue
            if cmd==['ende']:
                return 0
            if cmd==['labor']:
                import labor
                labor.main()
                print('Zurück im Bereichslabor.')
            elif cmd==['status']:
                print(f'Reichweite bis {model.reach} je Argument | {describe(model)}')
            elif len(cmd)==2 and cmd[0]=='demo':
                from teacher import promotion
                period = number(cmd[1])
                answer,verify = promotion(period)
                model = train(parent,answer,verify,LEVELS)
            elif len(cmd)==2 and cmd[0]=='lernen':
                maximum = number(cmd[1])
                if maximum<=32:
                    raise ValueError('bereits geschützt')
                levels = [v for v in LEVELS if v<maximum]+[maximum]
                print('Grundregel a mal b. Bis einschließlich 32 bei beiden Zahlen bleibt sie erhalten.')
                print('Bitte Ergebnisse eingeben. Mit abbruch kehrst du jederzeit zurück.')
                model = train(parent,full,judge,levels)
            elif len(cmd)==3 and cmd[0]=='test':
                predict(parent,model,(number(cmd[1]),number(cmd[2])))
            elif cmd==['speichern']:
                if model.expert is None:
                    print('Kein Spezialist vorhanden.')
                    continue
                with FILE.open('xb') as f:
                    f.write(model.dump())
                print('Spezialist gespeichert.')
            elif cmd==['laden']:
                loaded = s.Model.load(FILE.read_bytes(),parent)
                if loaded.protected!=32 or not loaded.expert:
                    raise ValueError('falscher Bestand')
                model = loaded
                print('Spezialist geladen.')
            else:
                print('Unbekannter Befehl.')
        except InterruptedError:
            print('Abgebrochen.')
        except (EOFError,KeyboardInterrupt):
            print()
            return 0
        except FileExistsError:
            print('Spezialist.json bleibt unverändert.')
        except ModuleNotFoundError:
            print('Optionales Modul fehlt. Bitte Paket vollständig entpacken.')
        except (OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError):
            print('Eingabe oder Datei ungültig. Bisheriger Stand bleibt erhalten.')


if __name__=='__main__':
    raise SystemExit(main())
