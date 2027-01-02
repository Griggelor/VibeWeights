"""Offline predictions from two independent heads and a fixed selection."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from vibeweights import growth12 as g,head12 as h

NAMES = ('lokal','mit Quellen')


def pack(bank):
    return g.encode(dict(version=1,heads=bank,checksum=g.digest(bank)))


def unpack(raw):
    obj = json.loads(raw)
    if type(obj) is not dict:
        raise ValueError('bad format')
    bank = obj.get('heads')
    if type(bank) is not list or len(bank)!=8 or pack(bank)!=raw:
        raise ValueError('invalid bank')
    for row in bank:
        if (type(row) is not list or len(row)!=3 or not all(map(h.valid,row[:2]))
                or type(row[2]) is not int or row[2] not in (0,1)):
            raise ValueError('invalid selection')
    return bank


def main():
    try:
        bank = unpack((ROOT/'Auswahl.json').read_bytes())
        rules = (ROOT/'Schalter.txt').read_text('utf8').splitlines()
        if len(rules)!=len(bank):
            raise ValueError('invalid rules')
    except (OSError,ValueError,TypeError,RecursionError):
        print('Paket unvollständig oder ungültig.')
        return 1
    print('VibeWeights PT12N63 | Acht Schalteraufgaben | Offline')
    print('Rot Blau Grün Weiß Schwarz Gelb | 1 an, 0 aus')
    print('regeln | test 4 101010 | demo 4 | obst | ende')
    while True:
        try:
            cmd = input('> ').lower().split()
            if cmd==['ende']:
                return 0
            if cmd==['regeln']:
                print(*rules,sep='\n')
                continue
            if cmd==['obst']:
                import planen
                planen.main()
                print('Zurück zu den Schaltern.')
                continue
            if len(cmd)<2 or cmd[1] not in tuple('12345678'):
                raise ValueError('invalid task')
            i = int(cmd[1])-1
            if len(cmd)==3 and cmd[0]=='test':
                a,b,j = bank[i]
                preds = g.infer(a,cmd[2]),g.infer(b,cmd[2])
                print(rules[i])
                print(f'Lokal {preds[0]} | mit Quellen {preds[1]} | Auswahl {NAMES[j]} → {preds[j]}')
            elif len(cmd)==2 and cmd[0]=='demo':
                print(rules[i],flush=True)
                reply = subprocess.run([sys.executable,'-I','-B','-X','utf8','lernen63.py',str(i)],
                        cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,timeout=60)
                if reply.returncode:
                    print('Optionaler Unterricht fehlt oder ist ungültig. NumPy und Dateien prüfen.')
                    continue
                result = json.loads(reply.stdout)
                if g.encode(result['heads'])!=g.encode(bank[i]):
                    print('Abweichende Köpfe oder Auswahl. Gespeicherte Modelle bleiben unverändert.')
                    continue
                print(*result['log'],sep='\n')
                print('Beide Köpfe und Auswahl wiederhergestellt.')
            else:
                print('Unbekannter Befehl.')
        except (ValueError,TypeError,KeyError,OSError,subprocess.TimeoutExpired):
            print('Ungültige Eingabe oder Unterricht nicht verfügbar.')
        except (EOFError,KeyboardInterrupt):
            return 0


if __name__=='__main__':
    raise SystemExit(main())
