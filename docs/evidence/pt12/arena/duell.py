"""Offline laboratory. Private learning and read-only prediction are separate."""
from copy import deepcopy
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import bereich as old
from tempo import Timer
from vibeweights import arena12 as a

def slot(cmd):
    if len(cmd)==1:
        return ROOT/'Duell.json'
    if len(cmd)==2:
        return ROOT/f'Duell-{old.number(cmd[1])}.json'
    raise ValueError('bad slot')


def status(model):
    print(f'Bis {model.reach} je Argument | {len(model.genes)} Spezialisten')
    for g in model.genes:
        var,other = ('b','a') if g.axis else ('a','b')
        condition = f'{var} >= {g.start}'
        if g.second:
            condition += f' und b >= {g.second}'
        effect = str(g.weight)
        if g.mode in ('rate','bulk'):
            effect += ' * '+other
        if g.mode=='bulk':
            effect += f' * ({var} // {g.start})'
        print(f'  {condition} | Korrektur {effect}')


def step(course,clock,x,answer,verify):
    if clock.observe(x):
        for _ in range(4):
            p = a.choose(clock.reach,course.history,course.blocked)
            course.offer(p,answer(p))
        ballots = course.propose(clock.reach)
        for token,p,value in ballots:
            ok = course.reply(token,verify(p,value))
        print(f'Anfrage {clock.count} | {course.competitors} Kandidaten |',
              'bestätigt' if ok else 'abgelehnt, Stand bleibt erhalten')
        status(course.model)


def demo(parent,name):
    from lesson import example
    answer,verify = example(name)
    course,clock = a.Arena(parent),a.Clock()
    for top in (64,128,256,512,1024,2048):
        for i in range(20):
            step(course,clock,(top-1,7+2*i),answer,verify)
    return course.model


def main():
    try:
        models,_ = old.l.load((ROOT/'student.json').read_bytes().strip())
        parent = list(models.values())[1]
        if parent!=a.e.seed()[1]:
            raise ValueError('unexpected head')
    except (OSError,ValueError,TypeError,KeyError,IndexError):
        print('Grundmodell konnte nicht geladen werden.')
        return 1
    course,clock = a.Arena(parent),a.Clock()
    model = course.model
    print('VibeWeights PT12N42 | Privates Rechenlabor | experimentell')
    print('demo doppelt | demo gemeinsam | test 150 140 | status | speichern 1 | laden 1')
    print('neu | neu bedarf | anfrage 150 140 | bereich | ende')
    while True:
        try:
            cmd = old.prompt('> ').split()
            if not cmd:
                continue
            if cmd==['ende']:
                return 0
            if cmd==['bereich']:
                old.main()
                print('Zurück im Rechenlabor.')
            elif cmd==['status']:
                status(model)
            elif cmd in (['neu'],['neu','bedarf']):
                course = a.Arena(parent)
                clock = Timer('pressure') if len(cmd)==2 else a.Clock()
                model = course.model
                print('Neuer Unterricht. Ergebnisse oder ja/nein/? eingeben. Abbruch mit abbruch.')
            elif len(cmd)==2 and cmd[0]=='demo':
                model = demo(parent,cmd[1])
                course = None
            elif len(cmd)==3 and cmd[0] in ('anfrage','test'):
                x = old.number(cmd[1]),old.number(cmd[2])
                if cmd[0]=='anfrage':
                    if course is None:
                        print('Nur zur Abfrage geladen. Mit neu einen eigenen Unterricht beginnen.')
                        continue
                    if min(x)<=5 or any(v%4==0 for v in x):
                        print('Für Unterricht reserviert. Bitte beide Zahlen ab 6 und nicht durch vier teilbar wählen.')
                        continue
                    draft,timing = deepcopy((course,clock))
                    step(draft,timing,x,old.full,old.judge)
                    course,clock,model = draft,timing,draft.model
                old.predict(parent,model,x)
            elif cmd[0]=='speichern':
                if not model.genes:
                    print('Keine Korrektur vorhanden.')
                    continue
                with slot(cmd).open('xb') as f:
                    f.write(model.dump())
                print('Duell gespeichert.')
            elif cmd[0]=='laden':
                loaded = a.Model.load(slot(cmd).read_bytes(),parent)
                if not loaded.genes:
                    raise ValueError('no correction')
                model,course = loaded,None
                print('Duell geladen.')
                status(model)
            else:
                print('Unbekannter Befehl.')
        except InterruptedError:
            print('Abgebrochen. Bisheriger Stand bleibt erhalten.')
        except (EOFError,KeyboardInterrupt):
            print()
            return 0
        except FileExistsError:
            print('Datei bleibt unverändert. Bitte eine andere Nummer verwenden.')
        except ModuleNotFoundError:
            print('Optionales Modul fehlt. Bitte Paket vollständig entpacken.')
        except (OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError):
            print('Eingabe oder Datei ungültig. Bisheriger Stand bleibt erhalten.')


if __name__=='__main__':
    raise SystemExit(main())
